#include "isp_crop.hpp"

namespace isp {

static int clamp(int v, int lo, int hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

void isp_crop(hls::stream<axis_t>& in,
              hls::stream<axis_t>& out,
              int in_width,
              int in_height,
              int crop_x,
              int crop_y,
              int crop_w,
              int crop_h) {
#pragma HLS interface axis port=in
#pragma HLS interface axis port=out
#pragma HLS interface s_axilite port=in_width bundle=CTRL
#pragma HLS interface s_axilite port=in_height bundle=CTRL
#pragma HLS interface s_axilite port=crop_x bundle=CTRL
#pragma HLS interface s_axilite port=crop_y bundle=CTRL
#pragma HLS interface s_axilite port=crop_w bundle=CTRL
#pragma HLS interface s_axilite port=crop_h bundle=CTRL
#pragma HLS interface s_axilite port=return bundle=CTRL
#pragma HLS pipeline II=1

    int x0 = clamp(crop_x, 0, in_width - 1);
    int y0 = clamp(crop_y, 0, in_height - 1);
    int w = clamp(crop_w, 1, in_width - x0);
    int h = clamp(crop_h, 1, in_height - y0);

    int y = 0;
    bool sof_emitted = false;
    for (int r = 0; r < in_height; ++r) {
        int x = 0;
        for (int c = 0; c < in_width; ++c) {
#pragma HLS loop_tripcount min=1 max=4096
            axis_t p = in.read();
            bool within_row = (r >= y0) && (r < y0 + h);
            bool within_col = (c >= x0) && (c < x0 + w);
            if (within_row && within_col) {
                int ox = c - x0;
                int oy = r - y0;
                axis_t q = p;
                q.user = (sof_emitted ? 0 : 1);
                q.last = (ox == w - 1) ? 1 : 0;
                q.keep = p.keep;
                q.strb = p.strb;
                q.id = p.id;
                q.dest = p.dest;
                out.write(q);
                sof_emitted = true;
            }
        }
        if (r >= y0 && r < y0 + h) {
            y++;
            if (y == h) {
                y = h;
            }
        }
    }
}

}
