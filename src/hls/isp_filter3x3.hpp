#pragma once
#include <hls_stream.h>
#include <ap_int.h>
#include <ap_axi_sdata.h>

namespace isp {

static const int PIXW = 24;  // 像素位宽
static const int COEFFW = 8; // 系数位宽
static const int ACCUMW = 32; // 累加器位宽
static const int LB_DEPTH = 4096; // 行缓冲最大深度

typedef ap_axiu<PIXW, 1, 1, 1> axis_t;
typedef ap_int<COEFFW> coeff_t;
typedef ap_int<ACCUMW> accum_t;

// 滤波器配置结构体
struct Filter3x3Config {
    // 滤波器系数 (3x3)
    coeff_t coeff[3][3];
    
    // 处理参数
    ap_uint<4> div_shift;     // 归一化移位
    ap_uint<COEFFW> rounding; // 舍入值
    bool clip_enable;         // 裁剪使能
    ap_uint<8> clip_min;      // 最小裁剪值
    ap_uint<8> clip_max;      // 最大裁剪值
    
    // 图像尺寸
    int in_width;
    int in_height;
    
    Filter3x3Config() {
        // 默认配置：恒等滤波器
        coeff[0][0] = 0; coeff[0][1] = 0; coeff[0][2] = 0;
        coeff[1][0] = 0; coeff[1][1] = 1; coeff[1][2] = 0;
        coeff[2][0] = 0; coeff[2][1] = 0; coeff[2][2] = 0;
        
        div_shift = 0;
        rounding = 0;
        clip_enable = true;
        clip_min = 0;
        clip_max = 255;
        in_width = 640;
        in_height = 480;
    }
};

// 3x3滤波器主函数
void isp_filter3x3(
    hls::stream<axis_t>& in,
    hls::stream<axis_t>& out,
    const Filter3x3Config& config
);

// 带AXI4-Lite接口的版本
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
);

} // namespace isp