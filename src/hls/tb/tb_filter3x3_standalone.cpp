#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <nlohmann/json.hpp>

using json = nlohmann::json;

// 简化的3x3滤波器配置结构体
struct Filter3x3Config {
    // 滤波器系数 (3x3)
    int coeff[3][3];
    
    // 处理参数
    int div_shift;     // 归一化移位
    int rounding;      // 舍入值
    int clip_enable;   // 裁剪使能 (0或1)
    int clip_min;      // 最小裁剪值
    int clip_max;      // 最大裁剪值
    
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
        clip_enable = 1;
        clip_min = 0;
        clip_max = 255;
        in_width = 640;
        in_height = 480;
    }
};

// 图像I/O辅助函数
std::vector<uint8_t> load_pgm_8bit(const std::string& path, int& width, int& height) {
    std::ifstream file(path);
    if (!file.is_open()) {
        throw std::runtime_error("Cannot open PGM file: " + path);
    }
    
    std::string magic;
    file >> magic;
    if (magic != "P2") {
        throw std::runtime_error("Only P2 ASCII PGM supported");
    }
    
    // 跳过注释
    std::string line;
    std::getline(file, line);
    while (file.peek() == '#') {
        std::getline(file, line);
    }
    
    // 读取尺寸
    file >> width >> height;
    
    // 读取最大值
    int maxval;
    file >> maxval;
    
    std::vector<uint8_t> image;
    image.reserve(width * height);
    
    int pixel;
    for (int i = 0; i < width * height; ++i) {
        file >> pixel;
        image.push_back(static_cast<uint8_t>(pixel));
    }
    
    return image;
}

void save_pgm_8bit(const std::string& path, const std::vector<uint8_t>& image, int width, int height) {
    std::ofstream file(path);
    if (!file.is_open()) {
        throw std::runtime_error("Cannot create PGM file: " + path);
    }
    
    file << "P2\n";
    file << width << " " << height << "\n";
    file << "255\n";
    
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            file << static_cast<int>(image[r * width + c]) << " ";
        }
        file << "\n";
    }
}

// 3x3滤波器配置解析器
class Filter3x3ConfigParser {
public:
    static Filter3x3Config parseConfig(const std::string& configPath) {
        std::ifstream file(configPath);
        if (!file.is_open()) {
            throw std::runtime_error("Cannot open config file: " + configPath);
        }
        
        json j;
        file >> j;
        
        Filter3x3Config config;
        
        // 检查增强格式
        if (j.contains("registers")) {
            const auto& registers = j["registers"];
            
            // 图像尺寸
            config.in_width = registers["in_width"]["value"];
            config.in_height = registers["in_height"]["value"];
            
            // 滤波器系数
            config.coeff[0][0] = registers["filter_coeff_00"]["value"];
            config.coeff[0][1] = registers["filter_coeff_01"]["value"];
            config.coeff[0][2] = registers["filter_coeff_02"]["value"];
            config.coeff[1][0] = registers["filter_coeff_10"]["value"];
            config.coeff[1][1] = registers["filter_coeff_11"]["value"];
            config.coeff[1][2] = registers["filter_coeff_12"]["value"];
            config.coeff[2][0] = registers["filter_coeff_20"]["value"];
            config.coeff[2][1] = registers["filter_coeff_21"]["value"];
            config.coeff[2][2] = registers["filter_coeff_22"]["value"];
            
            // 处理参数
            config.div_shift = registers["filter_div_shift"]["value"];
            config.rounding = registers["filter_rounding"]["value"];
            config.clip_enable = registers["clip_enable"]["value"];
            config.clip_min = registers["clip_min"]["value"];
            config.clip_max = registers["clip_max"]["value"];
            
        } else {
            // 简化格式
            config.in_width = j["in_width"];
            config.in_height = j["in_height"];
            
            // 默认系数：恒等滤波器
            config.coeff[0][0] = 0; config.coeff[0][1] = 0; config.coeff[0][2] = 0;
            config.coeff[1][0] = 0; config.coeff[1][1] = 1; config.coeff[1][2] = 0;
            config.coeff[2][0] = 0; config.coeff[2][1] = 0; config.coeff[2][2] = 0;
            
            config.div_shift = 0;
            config.rounding = 0;
            config.clip_enable = 1;
            config.clip_min = 0;
            config.clip_max = 255;
        }
        
        return config;
    }
};

// 3x3滤波器实现
std::vector<uint8_t> apply_filter3x3(
    const std::vector<uint8_t>& img,
    int width,
    int height,
    const Filter3x3Config& config
) {
    std::vector<uint8_t> output;
    output.reserve(width * height);
    
    // 行缓冲
    std::vector<uint8_t> line_buffer[2];
    line_buffer[0].resize(width);
    line_buffer[1].resize(width);
    
    // 3x3窗口
    int window[3][3];
    
    for (int row = 0; row < height; row++) {
        for (int col = 0; col < width; col++) {
            // 读取输入像素
            uint8_t current_pixel = img[row * width + col];
            
            // 更新窗口
            // 移位窗口
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 2; j++) {
                    window[i][j] = window[i][j+1];
                }
            }
            
            // 更新窗口最后一列
            if (row == 0) {
                window[0][2] = current_pixel;
                window[1][2] = current_pixel;
                window[2][2] = current_pixel;
            } else if (row == 1) {
                window[0][2] = line_buffer[0][col];
                window[1][2] = current_pixel;
                window[2][2] = current_pixel;
            } else {
                window[0][2] = line_buffer[0][col];
                window[1][2] = line_buffer[1][col];
                window[2][2] = current_pixel;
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
            int extended_window[3][3];
            
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    int wx = col + j - 1;
                    int wy = row + i - 1;
                    
                    // 边界处理
                    if (wx < 0) {
                        extended_window[i][j] = window[i][0]; // 左边界复制
                    } else if (wx >= width) {
                        extended_window[i][j] = window[i][1]; // 右边界复制
                    } else if (wy < 0) {
                        extended_window[i][j] = window[0][j]; // 上边界复制
                    } else if (wy >= height) {
                        extended_window[i][j] = window[1][j]; // 下边界复制
                    } else {
                        extended_window[i][j] = window[i][j];
                    }
                }
            }
            
            // 计算卷积
            int accum = 0;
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
            uint8_t output_pixel;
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
            
            output.push_back(output_pixel);
        }
    }
    
    return output;
}

int main(int argc, char* argv[]) {
    if (argc != 4) {
        std::cerr << "Usage: " << argv[0] << " <image_meta.json> <filter_config.json> <output.pgm>\n";
        std::cerr << "Example: " << argv[0] << " data/image_meta.json data/filter3x3_smooth_config.json output.pgm\n";
        return 1;
    }
    
    try {
        // 获取当前工作目录
        std::string cwd = ".";
        
        // 加载图像元数据
        std::ifstream metaFile(argv[1]);
        json meta;
        metaFile >> meta;
        
        std::string imagePath = meta["image_path"];
        int imgWidth = meta["width"];
        int imgHeight = meta["height"];
        
        // 如果imagePath是相对路径，尝试不同位置
        if (imagePath.find("/") == std::string::npos && imagePath.find("\\") == std::string::npos) {
            // 尝试不同位置
            std::vector<std::string> possible_paths = {
                imagePath,
                "data/" + imagePath,
                "../data/" + imagePath,
                "./data/" + imagePath
            };
            
            bool found = false;
            for (const auto& path : possible_paths) {
                std::ifstream test_file(path);
                if (test_file.good()) {
                    imagePath = path;
                    found = true;
                    break;
                }
            }
            
            if (!found) {
                std::cerr << "Cannot find image file: " << meta["image_path"] << std::endl;
                return 1;
            }
        }
        
        std::cout << "Loading image metadata...\n";
        std::cout << "Image: " << imagePath << " (" << imgWidth << "x" << imgHeight << ")\n";
        
        // 加载滤波器配置
        std::cout << "Loading filter configuration...\n";
        Filter3x3Config config = Filter3x3ConfigParser::parseConfig(argv[2]);
        
        // 验证尺寸匹配
        if (config.in_width != imgWidth || config.in_height != imgHeight) {
            std::cout << "⚠️  Dimension mismatch: config " << config.in_width << "x" << config.in_height 
                     << " vs image " << imgWidth << "x" << imgHeight << "\n";
            std::cout << "Using image dimensions for processing\n";
            config.in_width = imgWidth;
            config.in_height = imgHeight;
        }
        
        // 显示滤波器信息
        std::cout << "Filter coefficients:\n";
        for (int i = 0; i < 3; i++) {
            std::cout << "  ";
            for (int j = 0; j < 3; j++) {
                std::cout << config.coeff[i][j] << " ";
            }
            std::cout << "\n";
        }
        std::cout << "div_shift: " << config.div_shift << ", rounding: " << config.rounding << "\n";
        std::cout << "clip: [" << config.clip_min << ", " << config.clip_max << "] (enable: " << config.clip_enable << ")\n";
        
        // 加载图像
        std::cout << "Loading image from: " << imagePath << "\n";
        int loadedWidth, loadedHeight;
        std::vector<uint8_t> img = load_pgm_8bit(imagePath, loadedWidth, loadedHeight);
        
        if (loadedWidth != imgWidth || loadedHeight != imgHeight) {
            throw std::runtime_error("Loaded image dimensions don't match metadata");
        }
        
        // 应用滤波器
        std::cout << "Applying 3x3 filter...\n";
        std::vector<uint8_t> filtered = apply_filter3x3(img, imgWidth, imgHeight, config);
        
        // 保存输出
        std::cout << "Saving output to: " << argv[3] << "\n";
        save_pgm_8bit(argv[3], filtered, imgWidth, imgHeight);
        
        std::cout << "✓ 3x3 filter processing complete. Output saved to: " << argv[3] << "\n";
        return 0;
        
    } catch (const std::exception& e) {
        std::cerr << "✗ Error: " << e.what() << "\n";
        return 1;
    }
}