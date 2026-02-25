#include "isp_filter3x3.hpp"

namespace isp {

// 边界处理：duplicating模式
static ap_uint<8> duplicate_boundary(
    int x, int y, int width, int height,
    const ap_uint<8> window[3][3]
) {
    // 对于边界外的坐标，返回最近的边界像素值
    int clamped_x = (x < 0) ? 0 : (x >= width) ? (width - 1) : x;
    int clamped_y = (y < 0) ? 0 : (y >= height) ? (height - 1) : y;
    
    // 在3x3窗口中找到对应的像素
    int wx = clamped_x - (x < 0 ? -1 : (x >= width ? width - 1 : 0));
    int wy = clamped_y - (y < 0 ? -1 : (y >= height ? height - 1 : 0));
    
    return window[wy][wx];
}

// 3x3滤波器核心实现
void isp_filter3x3(
    hls::stream<axis_t>& in,
    hls::stream<axis_t>& out,
    const Filter3x3Config& config
) {
#pragma HLS interface axis port=in
#pragma HLS interface axis port=out
#pragma HLS interface s_axilite port=config bundle=CTRL
#pragma HLS interface s_axilite port=return bundle=CTRL
#pragma HLS pipeline II=1
#pragma HLS inline recursive

    const int width = config.in_width;
    const int height = config.in_height;
    
    // 行缓冲：缓存前两行数据
    static ap_uint<8> line_buffer[2][LB_DEPTH];
#pragma HLS array_partition variable=line_buffer complete dim=1
#pragma HLS bind_storage variable=line_buffer type=ram_s2p

    // 3x3滑动窗口
    ap_uint<8> window[3][3];
#pragma HLS array_partition variable=window complete dim=0

    // 当前像素和坐标
    ap_uint<8> current_pixel;
    int x = 0, y = 0;
    bool sof_emitted = false;

    // 主处理循环
    for (int row = 0; row < height; row++) {
        for (int col = 0; col < width; col++) {
#pragma HLS loop_flatten
#pragma HLS loop_tripcount min=1 max=4096

            // 读取输入像素
            axis_t input_axis = in.read();
            current_pixel = input_axis.data & 0xFF; // 提取8位像素值

            // 更新窗口
            // 移位窗口中的像素
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 2; j++) {
                    window[i][j] = window[i][j+1];
                }
            }

            // 更新窗口最后一列
            if (row == 0) {
                // 第一行：使用当前像素填充
                window[0][2] = current_pixel;
                window[1][2] = current_pixel;
                window[2][2] = current_pixel;
            } else if (row == 1) {
                // 第二行
                window[0][2] = line_buffer[0][col];  // 第一行的像素
                window[1][2] = current_pixel;      // 当前像素
                window[2][2] = current_pixel;      // 复制当前像素
            } else {
                // 正常情况
                window[0][2] = line_buffer[0][col];  // row-2
                window[1][2] = line_buffer[1][col];  // row-1
                window[2][2] = current_pixel;      // 当前row
            }

            // 更新行缓冲
            if (row > 0) {
                line_buffer[0][col] = line_buffer[1][col];
                line_buffer[1][col] = current_pixel;
            } else {
                line_buffer[0][col] = current_pixel;
                line_buffer[1][col] = current_pixel;
            }

            // 边界处理：duplicating模式
            ap_uint<8> extended_window[3][3];
#pragma HLS array_partition variable=extended_window complete dim=0

            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    int wx = col + j - 1;  // 窗口坐标
                    int wy = row + i - 1;

                    // 边界处理
                    if (wx < 0) {
                        // 左边界：复制第0列
                        extended_window[i][j] = window[i][0];
                    } else if (wx >= width) {
                        // 右边界：复制最后一列
                        extended_window[i][j] = window[i][1];
                    } else if (wy < 0) {
                        // 上边界：复制第0行
                        extended_window[i][j] = window[0][j];
                    } else if (wy >= height) {
                        // 下边界：复制最后一行
                        extended_window[i][j] = window[1][j];
                    } else {
                        // 正常区域
                        extended_window[i][j] = window[i][j];
                    }
                }
            }

            // 计算卷积
            accum_t accum = 0;
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    accum += extended_window[i][j] * config.coeff[i][j];
                }
            }

            // 归一化和舍入
            if (config.div_shift > 0) {
                accum = (accum + config.rounding) >> config.div_shift;
            } else {
                accum = accum + config.rounding;
            }

            // 裁剪
            ap_uint<8> output_pixel;
            if (config.clip_enable) {
                if (accum < config.clip_min) {
                    output_pixel = config.clip_min;
                } else if (accum > config.clip_max) {
                    output_pixel = config.clip_max;
                } else {
                    output_pixel = accum & 0xFF;
                }
            } else {
                output_pixel = accum & 0xFF;
            }

            // 生成输出
            axis_t output_axis;
            output_axis.data = output_pixel;
            output_axis.keep = input_axis.keep;
            output_axis.strb = input_axis.strb;
            output_axis.user = (col == 0 && row == 0) ? 1 : 0;  // SOF
            output_axis.last = (col == width - 1) ? 1 : 0;    // EOL
            output_axis.id = input_axis.id;
            output_axis.dest = input_axis.dest;

            out.write(output_axis);
        }
    }
}

// AXI4-Lite接口版本
void isp_filter3x3_axi(
    hls::stream<axis_t>& in,
    hls::stream<axis_t>& out,
    int in_width,
    int in_height,
    int coeff_00, int coeff_01, int coeff_02,
    int coeff_10, int coeff_11, int coeff_12,
    int coeff_20, int coeff_21, int coeff_22,
    int div_shift,
    int rounding,
    int clip_enable,
    int clip_min,
    int clip_max
) {
#pragma HLS interface axis port=in
#pragma HLS interface axis port=out
#pragma HLS interface s_axilite port=in_width bundle=CTRL
#pragma HLS interface s_axilite port=in_height bundle=CTRL
#pragma HLS interface s_axilite port=coeff_00 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_01 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_02 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_10 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_11 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_12 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_20 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_21 bundle=CTRL
#pragma HLS interface s_axilite port=coeff_22 bundle=CTRL
#pragma HLS interface s_axilite port=div_shift bundle=CTRL
#pragma HLS interface s_axilite port=rounding bundle=CTRL
#pragma HLS interface s_axilite port=clip_enable bundle=CTRL
#pragma HLS interface s_axilite port=clip_min bundle=CTRL
#pragma HLS interface s_axilite port=clip_max bundle=CTRL
#pragma HLS interface s_axilite port=return bundle=CTRL
#pragma HLS pipeline II=1

    Filter3x3Config config;
    config.in_width = in_width;
    config.in_height = in_height;
    config.coeff[0][0] = coeff_00;
    config.coeff[0][1] = coeff_01;
    config.coeff[0][2] = coeff_02;
    config.coeff[1][0] = coeff_10;
    config.coeff[1][1] = coeff_11;
    config.coeff[1][2] = coeff_12;
    config.coeff[2][0] = coeff_20;
    config.coeff[2][1] = coeff_21;
    config.coeff[2][2] = coeff_22;
    config.div_shift = div_shift;
    config.rounding = rounding;
    config.clip_enable = clip_enable;
    config.clip_min = clip_min;
    config.clip_max = clip_max;

    isp_filter3x3(in, out, config);
}

} // namespace isp