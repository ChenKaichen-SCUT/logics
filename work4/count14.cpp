// Count all tables for a fixed D=14 pattern, without a SAT solver.
// Format: m number_of_constraints, then sorted i j k and weight (half failures).
// A repeated label designates the directed absorption failure.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;

struct Item { int i,j,k,w; };
struct Grid {
    int cell[12][12];
    bool dirty;
    bool put(int i,int j,int value) {
        if (cell[i][j] >= 0) return cell[i][j] == value;
        cell[i][j]=cell[j][i]=value;
        dirty=true;
        return true;
    }
};
int m;
int penalty[12][12][12];
vector<Item> constraints;
vector<pair<int,int>> order;

bool propagate(Grid& a) {
    do {
        a.dirty=false;
        for (auto [i,j,k,w] : constraints) {
            // The three addresses are fully symmetric. Determine all available results.
            int pts[3]={i,j,k}, left[3], right[3], known=-1, mask=0;
            bool full=true;
            for (int z=0;z<3;++z) {
                left[z]=a.cell[pts[(z+1)%3]][pts[(z+2)%3]];
                right[z]=pts[z];
                int r=left[z]<0 ? -1 : a.cell[left[z]][right[z]];
                if (r<0) full=false;
                else {
                    mask |= 1<<r;
                    known=r;
                }
            }
            int n=__builtin_popcount((unsigned)mask);
            int goal=w==0?1:(w==3?3:2);
            if (n>goal || (full && n!=goal)) return false;
            if (goal==1 && known>=0) {
                for (int z=0;z<3;++z)
                    if (left[z]>=0 && !a.put(left[z],right[z],known)) return false;
            }
        }
    } while (a.dirty);
    return true;
}

int64_t count_tables(Grid a, unsigned pos) {
    if (!propagate(a)) return 0;
    while (pos<order.size() && a.cell[order[pos].first][order[pos].second]>=0) ++pos;
    if (pos==order.size()) return 1;
    auto [i,j]=order[pos];
    int64_t total=0;
    for (int v=0;v<m+2;++v) {
        a.cell[i][j]=a.cell[j][i]=v;
        total+=count_tables(a,pos+1);
    }
    return total;
}

int main() {
    int num;
    while (cin>>m>>num) {
        assert(2<=m && m<=10);
        for (auto& row:penalty) for (auto& col:row) fill(begin(col),end(col),0);
        order.clear();
        constraints.clear();
        auto use=[](int i,int j) {
            auto edge=make_pair(i,j);
            if (i!=j && find(order.begin(),order.end(),edge)==order.end()) order.push_back(edge);
        };
        int sum=0;
        while (num--) {
            int i,j,k,w;
            cin>>i>>j>>k>>w;
            assert(i<=j && j<=k && k<m && i<k && !penalty[i][j][k]);
            penalty[i][j][k]=w;
            sum+=w;
            use(i,j); use(i,k); use(j,k);
        }
        assert(sum==7);
        Grid a{};
        for (auto& row:a.cell) fill(begin(row),end(row),-1);
        for (int i=0;i<m+2;++i) {
            a.put(i,i,i); a.put(i,m,i); a.put(i,m+1,m+1);
        }
        for (int i=0;i<m;++i) for (int j=i+1;j<m;++j) {
            use(i,j);
            constraints.push_back({i,i,j,penalty[i][i][j]});
            constraints.push_back({i,j,j,penalty[i][j][j]});
        }
        for (int i=0;i<m;++i) for (int j=i+1;j<m;++j)
            for (int k=j+1;k<m;++k) constraints.push_back({i,j,k,penalty[i][j][k]});
        cout<<count_tables(a,0)<<endl;
    }
}
