#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <nlohmann/json.hpp>

using json = nlohmann::json;

struct CropConfig {
    int in_width;
    int in_height;
    int x;
    int y;
    int w;
    int h;
};

class EnhancedCropConfigParser {
public:
    static CropConfig parseConfig(const std::string& configPath) {
        std::ifstream file(configPath);
        if (!file.is_open()) {
            throw std::runtime_error("Cannot open config file: " + configPath);
        }
        
        json j;
        file >> j;
        
        CropConfig config;
        
        // Check for enhanced format with register metadata
        if (j.contains("registers")) {
            const auto& registers = j["registers"];
            
            config.in_width = registers["in_width"]["value"];
            config.in_height = registers["in_height"]["value"];
            config.x = registers["x"]["value"];
            config.y = registers["y"]["value"];
            config.w = registers["w"]["value"];
            config.h = registers["h"]["value"];
            
            // Validate register constraints
            validateRegister(registers["in_width"], "in_width");
            validateRegister(registers["in_height"], "in_height");
            validateRegister(registers["x"], "x");
            validateRegister(registers["y"], "y");
            validateRegister(registers["w"], "w");
            validateRegister(registers["h"], "h");
            
        } else {
            // Legacy flat format
            config.in_width = j["in_width"];
            config.in_height = j["in_height"];
            config.x = j["x"];
            config.y = j["y"];
            config.w = j["w"];
            config.h = j["h"];
        }
        
        return config;
    }
    
private:
    static void validateRegister(const json& reg, const std::string& name) {
        if (!reg.contains("value") || !reg.contains("min") || !reg.contains("max")) {
            return; // Skip validation if metadata not present
        }
        
        int value = reg["value"];
        int min_val = reg["min"];
        int max_val = reg["max"];
        
        if (value < min_val || value > max_val) {
            throw std::runtime_error("Register '" + name + "' value " + 
                                   std::to_string(value) + " out of range [" + 
                                   std::to_string(min_val) + ", " + 
                                   std::to_string(max_val) + "]");
        }
    }
};

// Enhanced crop function
std::vector<uint16_t> crop_image_enhanced(const std::vector<uint16_t>& img, const CropConfig& config) {
    std::vector<uint16_t> out;
    out.reserve(config.w * config.h);
    
    for (int r = 0; r < config.h; ++r) {
        for (int c = 0; c < config.w; ++c) {
            int src_r = config.y + r;
            int src_c = config.x + c;
            
            if (src_r >= 0 && src_r < config.in_height && src_c >= 0 && src_c < config.in_width) {
                out.push_back(img[src_r * config.in_width + src_c]);
            } else {
                out.push_back(0); // Out of bounds - fill with 0
            }
        }
    }
    
    return out;
}

// PGM I/O functions
std::vector<uint16_t> load_pgm_enhanced(const std::string& path, int& width, int& height) {
    std::ifstream file(path);
    if (!file.is_open()) {
        throw std::runtime_error("Cannot open PGM file: " + path);
    }
    
    std::string magic;
    file >> magic;
    if (magic != "P2") {
        throw std::runtime_error("Only P2 ASCII PGM supported");
    }
    
    // Skip comments
    std::string line;
    std::getline(file, line); // finish first line
    while (file.peek() == '#') {
        std::getline(file, line);
    }
    
    // Read width and height
    file >> width >> height;
    
    // Read max value
    int maxval;
    file >> maxval;
    
    std::vector<uint16_t> img;
    img.reserve(width * height);
    
    int pixel;
    for (int i = 0; i < width * height; ++i) {
        file >> pixel;
        img.push_back(pixel);
    }
    
    return img;
}

void save_pgm_enhanced(const std::string& path, const std::vector<uint16_t>& img, int width, int height) {
    std::ofstream file(path);
    if (!file.is_open()) {
        throw std::runtime_error("Cannot create PGM file: " + path);
    }
    
    file << "P2\n";
    file << width << " " << height << "\n";
    file << "255\n";
    
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            file << img[r * width + c] << " ";
        }
        file << "\n";
    }
}

int main(int argc, char* argv[]) {
    if (argc != 4) {
        std::cerr << "Usage: " << argv[0] << " <image_meta.json> <crop_config.json> <output.pgm>\n";
        return 1;
    }
    
    try {
        // Load image metadata
        std::ifstream metaFile(argv[1]);
        json meta;
        metaFile >> meta;
        
        std::string imagePath = meta["image_path"];
        int imgWidth = meta["width"];
        int imgHeight = meta["height"];
        
        // Load crop configuration
        std::cout << "Loading crop configuration...\n";
        CropConfig config = EnhancedCropConfigParser::parseConfig(argv[2]);
        
        // Validate dimensions
        if (config.in_width != imgWidth || config.in_height != imgHeight) {
            throw std::runtime_error("Dimension mismatch: config " + 
                                   std::to_string(config.in_width) + "x" + 
                                   std::to_string(config.in_height) + 
                                   " vs image " + std::to_string(imgWidth) + "x" + 
                                   std::to_string(imgHeight));
        }
        
        // Validate crop bounds
        if (config.x + config.w > imgWidth) {
            throw std::runtime_error("Crop width exceeds image width");
        }
        if (config.y + config.h > imgHeight) {
            throw std::runtime_error("Crop height exceeds image height");
        }
        
        std::cout << "Configuration validated successfully\n";
        std::cout << "Crop parameters: x=" << config.x << " y=" << config.y 
                  << " w=" << config.w << " h=" << config.h << "\n";
        
        // Load image
        std::cout << "Loading image from: " << imagePath << "\n";
        int loadedWidth, loadedHeight;
        std::vector<uint16_t> img = load_pgm_enhanced(imagePath, loadedWidth, loadedHeight);
        
        if (loadedWidth != imgWidth || loadedHeight != imgHeight) {
            throw std::runtime_error("Loaded image dimensions don't match metadata");
        }
        
        // Apply crop
        std::cout << "Applying crop...\n";
        std::vector<uint16_t> cropped = crop_image_enhanced(img, config);
        
        // Save output
        std::cout << "Saving output to: " << argv[3] << "\n";
        save_pgm_enhanced(argv[3], cropped, config.w, config.h);
        
        std::cout << "✓ Processing complete. Output saved to: " << argv[3] << "\n";
        return 0;
        
    } catch (const std::exception& e) {
        std::cerr << "✗ Error: " << e.what() << "\n";
        return 1;
    }
}