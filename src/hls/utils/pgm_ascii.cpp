#include "pgm_ascii.hpp"
#include <fstream>
#include <sstream>

namespace isp {

static bool read_non_comment(std::istream& is, std::string& out) {
    do {
        if (!std::getline(is, out)) return false;
    } while (!out.empty() && out[0] == '#');
    return true;
}

bool read_pgm_ascii(const std::string& path, int& width, int& height, int& maxval, std::vector<uint16_t>& out) {
    std::ifstream f(path);
    if (!f.good()) return false;
    std::string line;
    if (!std::getline(f, line)) return false;
    if (line != "P2") return false;
    if (!read_non_comment(f, line)) return false;
    {
        std::istringstream ss(line);
        ss >> width >> height;
    }
    if (!read_non_comment(f, line)) return false;
    {
        std::istringstream ss(line);
        ss >> maxval;
    }
    out.clear();
    int val;
    while (f >> val) {
        out.push_back(static_cast<uint16_t>(val));
    }
    return static_cast<int>(out.size()) == width * height;
}

bool write_pgm_ascii(const std::string& path, int width, int height, int maxval, const std::vector<uint16_t>& data) {
    if (static_cast<int>(data.size()) != width * height) return false;
    std::ofstream f(path);
    if (!f.good()) return false;
    f << "P2\n";
    f << width << " " << height << "\n";
    f << maxval << "\n";
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            int idx = r * width + c;
            f << static_cast<int>(data[idx]);
            if (c + 1 < width) f << " ";
        }
        f << "\n";
    }
    return true;
}

}
