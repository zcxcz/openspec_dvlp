#include "json_crop_config.hpp"
#include <fstream>
#include <sstream>
#include <algorithm>

namespace isp {

static bool find_int(const std::string& s, const std::string& key, int& out) {
    auto pos = s.find("\"" + key + "\"");
    if (pos == std::string::npos) return false;
    pos = s.find(":", pos);
    if (pos == std::string::npos) return false;
    // skip whitespace
    while (pos < s.size() && (s[pos] == ':' || s[pos] == ' ')) ++pos;
    // read integer
    std::string num;
    while (pos < s.size() && (s[pos] == '-' || (s[pos] >= '0' && s[pos] <= '9'))) {
        num.push_back(s[pos++]);
    }
    if (num.empty()) return false;
    out = std::stoi(num);
    return true;
}

bool load_crop_config_json(const std::string& path, CropConfig& out) {
    std::ifstream f(path);
    if (!f.good()) return false;
    std::stringstream ss;
    ss << f.rdbuf();
    std::string s = ss.str();
    return find_int(s, "in_width", out.in_width) &&
           find_int(s, "in_height", out.in_height) &&
           find_int(s, "x", out.x) &&
           find_int(s, "y", out.y) &&
           find_int(s, "w", out.w) &&
           find_int(s, "h", out.h);
}

}
