#pragma once
#include <string>
#include <vector>
#include <cstdint>

namespace isp {
bool read_pgm_ascii(const std::string& path, int& width, int& height, int& maxval, std::vector<uint16_t>& out);
bool write_pgm_ascii(const std::string& path, int width, int height, int maxval, const std::vector<uint16_t>& data);
}
