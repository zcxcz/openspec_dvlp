#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
#include "../utils/json_crop_config.hpp"
#include "../utils/pgm_ascii.hpp"

// Simple crop implementation for testing
std::vector<uint16_t> crop_image(const std::vector<uint16_t>& img, int in_w, int in_h, int x, int y, int w, int h) {
    std::vector<uint16_t> out;
    out.reserve(w * h);
    for (int r = 0; r < h; ++r) {
        for (int c = 0; c < w; ++c) {
            int src_r = y + r;
            int src_c = x + c;
            if (src_r >= 0 && src_r < in_h && src_c >= 0 && src_c < in_w) {
                out.push_back(img[src_r * in_w + src_c]);
            } else {
                out.push_back(0); // pad with zero
            }
        }
    }
    return out;
}

int main(int argc, char** argv) {
    std::string meta_path = "data/image_meta.json";
    std::string cfg_path = "data/crop_config.json";
    std::string out_path = "data/out/crop_output_standalone.pgm";
    if (argc > 1) meta_path = argv[1];
    if (argc > 2) cfg_path = argv[2];
    if (argc > 3) out_path = argv[3];

    int width = 0, height = 0, maxval = 255;
    std::vector<uint16_t> img;
    if (!isp::read_pgm_ascii("data/sample.pgm", width, height, maxval, img)) {
        std::cerr << "read pgm failed\n";
        return 1;
    }
    isp::CropConfig cfg;
    if (!isp::load_crop_config_json(cfg_path, cfg)) {
        std::cerr << "load json failed\n";
        return 1;
    }
    
    // Use the crop configuration
    std::vector<uint16_t> cropped = crop_image(img, cfg.in_width, cfg.in_height, cfg.x, cfg.y, cfg.w, cfg.h);
    
    if (!isp::write_pgm_ascii(out_path, cfg.w, cfg.h, maxval, cropped)) {
        std::cerr << "write pgm failed\n";
        return 1;
    }
    std::cout << "ok\n";
    return 0;
}