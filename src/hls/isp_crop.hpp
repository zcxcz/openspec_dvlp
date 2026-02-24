#pragma once
#include <hls_stream.h>
#include <ap_int.h>
#include <ap_axi_sdata.h>

namespace isp {

static const int PIXW = 24;
typedef ap_axiu<PIXW, 1, 1, 1> axis_t;

void isp_crop(hls::stream<axis_t>& in,
              hls::stream<axis_t>& out,
              int in_width,
              int in_height,
              int crop_x,
              int crop_y,
              int crop_w,
              int crop_h);

}
