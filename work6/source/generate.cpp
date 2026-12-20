// Optional reconstruction of the positive witness file. C++17.
// Search is only a way to find tables. check.py tests the defining equation.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
using namespace std;

namespace {
constexpr char digits[] = "0123456789ABCDEF";
mt19937 engine(1152963);
int draw(int m) { return int(engine() % m); }
int M(int n) { return n * n * (n - 1); }

struct Table {
    int n;
    int a[16][16]{};
    explicit Table(int order) : n(order) {
        for (int i = 0; i < n; ++i) a[i][i] = i;
    }
    void put(int i, int j, int value) { a[i][j] = a[j][i] = value; }
    int count() const {
        // Count two-input multisets and distinct triples up to reversal.
        int half = 0;
        for (int i = 1; i < n; ++i) for (int j = 0; j < i; ++j) {
            int x = a[i][j];
            half += (a[i][x] != x) + (a[j][x] != x);
            for (int h = 0; h < j; ++h) {
                int p = a[h][x], q = a[i][a[j][h]], r = a[j][a[i][h]];
                half += (p != q) + (q != r) + (r != p);
            }
        }
        return 2 * half;
    }
    string encode() const {
        string word;
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j)
            word.push_back(digits[a[i][j]]);
        return word;
    }
    void decode(const string& word) {
        int h = 0;
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) {
            char c = word.at(h++);
            put(i, j, c > '9' ? c - 'A' + 10 : c - '0');
        }
    }
};

void generate(int n) {
    int lo = n == 5 ? 4 : M(n - 1) + 2;
    int hi = M(n);
    // The initial exploratory pass used construction I alone.
    // Retain its random stream, then emit only the shorter interval needed.
    if (n >= 15) hi -= 2 * M(5) + M(n - 10) - 2;
    const int end = n == 15 ? 2652 : (n == 16 ? 3162 : hi);
    map<int, string> found;
    set<int> todo;
    for (int k = lo; k <= hi; k += 2) todo.insert(k);
    Table table(n);
    auto record = [&]() {
        int k = table.count();
        if (todo.erase(k)) found[k] = table.encode();
        return k;
    };
    for (int pass = 0; pass < 4500 && !todo.empty(); ++pass) {
        int mode = draw(4);
        int cutoff = mode == 0 ? draw(n) : 0;
        int bound = mode == 1 ? n - 1 : n;
        for (int i = 1; i < n; ++i) for (int j = 0; j < i; ++j) {
            int k = draw(bound);
            if (mode != 0) while (k == i || k == j) k = draw(bound);
            if (i <= cutoff) k = j;
            if (mode == 1 && i == n - 1 && draw(2)) k = j;
            table.put(i, j, k);
        }
        record();
        for (int i = 0; i < 8; ++i) {
            int x = draw(n);
            int y = draw(n);
            if (x != y) {
                table.put(x, y, draw(n));
                record();
            }
        }
    }
    // For remaining targets, start from a table near the desired count.
    for (int pass = 0; !todo.empty() && pass < 200; ++pass) {
        if (found.empty()) throw runtime_error("no starting table");
        int target = pass % 2 ? *todo.begin() : *todo.rbegin();
        auto it = found.lower_bound(target);
        if (it == found.end()) --it;
        else if (it != found.begin() && abs(prev(it)->first - target) <
                 abs(it->first - target)) --it;
        table.decode(it->second);
        for (int step = 0; step < 40 && todo.count(target); ++step) {
            int x = draw(n);
            int y = draw(n);
            if (x == y) continue;
            int best = 1000000, ties = 0, choice = 0;
            for (int z = 0; z < n; ++z) {
                table.put(x, y, z);
                int distance = abs(target - record());
                if (distance < best) { best = distance; ties = 0; }
                if (distance == best && draw(++ties) == 0) choice = z;
            }
            table.put(x, y, draw(25) == 0 ? draw(n) : choice);
        }
    }
    // Keep the five explicitly printed seeds identical in both files.
    if (n == 5) found[98] = "2112040432";
    if (n == 6) found[hi] = "315324504431220";
    if (n == 8) found[hi] = "2146116053374013507270213262";
    if (n == 10) found[hi] = "918713523785686579339463605958180704227941254";
    if (n == 14) found[hi] =
        "DC98314136D14DD70DC26290079C944A1DA890C126D77A05"
        "5A80C8389AB87A38C348971326343442B6118C2BA43";
    if (n == 13) {
        for (int i = 1; i < n; ++i) for (int j = 0; j < i; ++j)
            table.put(i, j, 7 * (i + j) % 13);
        found[hi] = table.encode();
    }
    for (int k = lo; k <= end; k += 2)
        cout << n << '\t' << k << '\t' << found.at(k) << '\n';
}
}  // namespace

int main() {
    for (int n = 5; n <= 16; ++n) generate(n);
}
