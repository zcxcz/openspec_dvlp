#include <hls_stream.h>
#include <ap_int.h>
#include <ap_axi_sdata.h>
#include <vector>
#include <string>
#include <iostream>
#include "../isp_crop.hpp"
#include "../utils/json_crop_config.hpp"
#include "../utils/pgm_ascii.hpp"

using namespace isp;

static void feed_stream(hls::stream<axis_t>& s, const std::vector<uint16_t>& img, int width, int height) {
    int idx = 0;
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            axis_t p;
            ap_uint<PIXW> data = img[idx++];
            p.data = data;
            p.keep = -1;
            p.strb = 0;
            p.user = (r == 0 && c == 0) ? 1 : 0;
            p.last = (c == width - 1) ? 1 : 0;
            p.id = 0;
            p.dest = 0;
            s.write(p);
        }
    }
}

static void drain_stream(hls::stream<axis_t>& s, std::vector<uint16_t>& out, int out_w, int out_h) {
    out.resize(out_w * out_h);
    int idx = 0;
    for (int r = 0; r < out_h; ++r) {
        for (int c = 0; c < out_w; ++c) {
            axis_t p = s.read();
            out[idx++] = static_cast<uint16_t>(p.data.to_int());
        }
    }
}

int main(int argc, char** argv) {
    std::string meta_path = "data/image_meta.json";
    std::string cfg_path = "data/crop_config.json";
    std::string out_path = "data/out/crop_output_tb.pgm";
    if (argc > 1) meta_path = argv[1];
    if (argc > 2) cfg_path = argv[2];
    if (argc > 3) out_path = argv[3];

    int width = 0, height = 0, maxval = 255;
    std::vector<uint16_t> img;
    if (!read_pgm_ascii("data/sample.pgm", width, height, maxval, img)) {
        std::cerr << "read pgm failed\n";
        return 1;
    }
    CropConfig cfg;
    if (!load_crop_config_json(cfg_path, cfg)) {
        std::cerr << "load json failed\n";
        return 1;
    }
    hls::stream<axis_t> in, out_s;
    feed_stream(in, img, width, height);
    isp_crop(in, out_s, cfg.in_width, cfg.in_height, cfg.x, cfg.y, cfg.w, cfg.h);
    std::vector<uint16_t> cropped;
    drain_stream(out_s, cropped, cfg.w, cfg.h);
    if (!write_pgm_ascii(out_path, cfg.w, cfg.h, maxval, cropped)) {
        std::cerr << "write pgm failed\n";
        return 1;
    }
    std::cout << "ok\n";
    return 0;
}
