#pragma once
#include <string>

namespace isp {
struct CropConfig {
    int in_width;
    int in_height;
    int x;
    int y;
    int w;
    int h;
};

bool load_crop_config_json(const std::string& path, CropConfig& out);
}
