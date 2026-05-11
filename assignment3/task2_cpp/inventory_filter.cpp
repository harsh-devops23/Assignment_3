/*
 * inventory_filter.cpp
 *
 * Loads inventory.json and filters host records by a command-line criterion:
 *   memory  -> host with the largest RAM
 *   cpu     -> host with the fastest processor
 *   linux   -> all Linux hosts
 *   windows -> all Windows hosts
 *
 * Build:
 *   g++ -std=c++17 -o inventory_filter inventory_filter.cpp
 *
 * Run:
 *   ./inventory_filter memory
 *   ./inventory_filter cpu
 *   ./inventory_filter linux
 *   ./inventory_filter windows
 */

#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// -------------------------------------------------------------------------
// Data model
// -------------------------------------------------------------------------

struct Host {
    std::string ip, os, memory, cpu, disk;

    // Parse numeric gigabytes out of a string like "4GB" or "512MB"
    double ramGB() const {
        auto stripped = removeAlpha(memory);
        double v = safeDouble(stripped);
        if (containsCI(memory, "mb")) v /= 1024.0;
        return v;
    }

    // Parse numeric GHz out of a string like "3.2Ghz"
    double cpuSpeed() const {
        return safeDouble(removeAlpha(cpu));
    }

    void display() const {
        std::cout
            << "  IP      : " << ip     << "\n"
            << "  OS      : " << os     << "\n"
            << "  Memory  : " << memory << "\n"
            << "  CPU     : " << cpu    << "\n"
            << "  Disk    : " << disk   << "\n";
    }

private:
    static std::string removeAlpha(const std::string& s) {
        std::string out;
        for (char c : s)
            if (!std::isalpha(static_cast<unsigned char>(c))) out += c;
        return out;
    }

    static double safeDouble(const std::string& s) {
        try   { return std::stod(s); }
        catch (...) { return 0.0; }
    }

    static bool containsCI(const std::string& haystack, const std::string& needle) {
        auto lower = [](std::string t) {
            for (auto& c : t) c = static_cast<char>(std::tolower(c));
            return t;
        };
        return lower(haystack).find(lower(needle)) != std::string::npos;
    }
};

// -------------------------------------------------------------------------
// JSON loader  (purpose-built for the fixed inventory.json schema)
// -------------------------------------------------------------------------

class JsonLoader {
public:
    explicit JsonLoader(const std::string& path) {
        std::ifstream ifs(path);
        if (!ifs) throw std::runtime_error("Cannot open: " + path);
        std::ostringstream buf;
        buf << ifs.rdbuf();
        loadHosts(buf.str());
    }

    const std::vector<Host>& hosts() const { return hosts_; }

private:
    std::vector<Host> hosts_;

    // Pull the value that follows a JSON key inside an object substring
    std::string pluck(const std::string& block, const std::string& key) const {
        std::string needle = "\"" + key + "\"";
        auto p = block.find(needle);
        if (p == std::string::npos) return {};
        p = block.find(':', p + needle.size());
        if (p == std::string::npos) return {};
        while (++p < block.size() && (block[p] == ' ' || block[p] == '\t'));
        if (p >= block.size()) return {};

        if (block[p] == '"') {
            auto e = block.find('"', ++p);
            return e == std::string::npos ? "" : block.substr(p, e - p);
        }
        // Bare value (number / bool)
        auto e = block.find_first_of(",}\n", p);
        auto val = block.substr(p, e - p);
        val.erase(val.find_last_not_of(" \t\r\n") + 1);
        return val;
    }

    void loadHosts(const std::string& json) {
        // Find the outer "inventory" object
        auto anchor = json.find("\"inventory\"");
        if (anchor == std::string::npos)
            throw std::runtime_error("'inventory' key missing from JSON.");

        auto start = json.find('{', anchor + 11);
        if (start == std::string::npos)
            throw std::runtime_error("Malformed JSON: no '{' after 'inventory'.");

        std::size_t cur = start + 1;
        while (cur < json.size()) {
            // Locate the next quoted key (IP address)
            auto qs = json.find('"', cur);
            if (qs == std::string::npos) break;
            auto qe = json.find('"', qs + 1);
            if (qe == std::string::npos) break;
            std::string ipKey = json.substr(qs + 1, qe - qs - 1);

            if (ipKey.find('.') == std::string::npos) { cur = qe + 1; continue; }

            // Locate the host object that follows the key
            auto os = json.find('{', qe + 1);
            if (os == std::string::npos) break;
            int depth = 1;
            std::size_t oe = os + 1;
            while (oe < json.size() && depth) {
                depth += (json[oe] == '{') - (json[oe] == '}');
                ++oe;
            }
            std::string block = json.substr(os, oe - os);

            Host h;
            h.ip     = pluck(block, "ip");
            h.os     = pluck(block, "os");
            h.memory = pluck(block, "memory");
            h.cpu    = pluck(block, "cpu");
            h.disk   = pluck(block, "disk");
            hosts_.push_back(h);

            cur = oe;
        }
    }
};

// -------------------------------------------------------------------------
// Filter logic
// -------------------------------------------------------------------------

class HostFilter {
public:
    explicit HostFilter(const std::vector<Host>& hosts) : hosts_(hosts) {}

    void run(const std::string& raw) const {
        std::string criterion = toLower(raw);

        if (criterion == "memory")  return showMaxRAM();
        if (criterion == "cpu")     return showMaxCPU();
        if (criterion == "linux" || criterion == "windows") return showByOS(raw);

        throw std::invalid_argument(
            "Unknown criterion '" + raw + "'. "
            "Use: memory | cpu | linux | windows");
    }

private:
    const std::vector<Host>& hosts_;

    static std::string toLower(std::string s) {
        for (auto& c : s) c = static_cast<char>(std::tolower(c));
        return s;
    }

    static std::string capitalise(std::string s) {
        if (!s.empty()) {
            s[0] = static_cast<char>(std::toupper(s[0]));
            for (std::size_t i = 1; i < s.size(); ++i)
                s[i] = static_cast<char>(std::tolower(s[i]));
        }
        return s;
    }

    void showMaxRAM() const {
        if (hosts_.empty()) { std::cout << "No hosts found.\n"; return; }
        auto best = std::max_element(hosts_.begin(), hosts_.end(),
            [](const Host& a, const Host& b){ return a.ramGB() < b.ramGB(); });
        std::cout << "Host with highest RAM:\n";
        best->display();
    }

    void showMaxCPU() const {
        if (hosts_.empty()) { std::cout << "No hosts found.\n"; return; }
        auto best = std::max_element(hosts_.begin(), hosts_.end(),
            [](const Host& a, const Host& b){ return a.cpuSpeed() < b.cpuSpeed(); });
        std::cout << "Host with fastest CPU:\n";
        best->display();
    }

    void showByOS(const std::string& raw) const {
        std::string target = capitalise(raw);
        std::cout << "Hosts running " << target << ":\n";
        bool any = false;
        for (const auto& h : hosts_) {
            if (h.os == target) { h.display(); std::cout << "\n"; any = true; }
        }
        if (!any) std::cout << "  (none found)\n";
    }
};

// -------------------------------------------------------------------------
// Entry point
// -------------------------------------------------------------------------

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "[Error] Criterion required.\n"
                  << "Usage: ./inventory_filter <memory|cpu|linux|windows>\n";
        return 1;
    }

    try {
        JsonLoader loader("inventory.json");
        HostFilter filter(loader.hosts());
        filter.run(argv[1]);
    }
    catch (const std::invalid_argument& ex) {
        std::cerr << "[Error] " << ex.what() << "\n"; return 1;
    }
    catch (const std::runtime_error& ex) {
        std::cerr << "[Error] " << ex.what() << "\n"; return 2;
    }
    return 0;
}
