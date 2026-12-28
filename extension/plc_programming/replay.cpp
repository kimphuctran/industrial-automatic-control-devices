// Read one input image per line: Run Present QualityOK MassG.
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include "opta_inspection/inspection.hpp"

int main() {
    inspection::Inspector station;
    std::string line;
    unsigned line_number = 0;
    while (std::getline(std::cin, line)) {
        ++line_number;
        std::istringstream input(line);
        int run, present, quality_ok;
        std::int32_t mass_g;
        std::string extra;
        if (!(input >> run >> present >> quality_ok >> mass_g) || (input >> extra)
                || run < 0 || run > 1 || present < 0 || present > 1
                || quality_ok < 0 || quality_ok > 1) {
            std::cerr << "Invalid input image on line " << line_number << '\n';
            return 1;
        }
        auto result = station.scan(run != 0, present != 0, quality_ok != 0, mass_g);
        std::cout << result.state << ' ' << result.event << '\n';
    }
    return std::cin.bad() ? 1 : 0;
}
