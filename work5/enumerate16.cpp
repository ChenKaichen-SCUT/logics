// Enumerate all labelled blocks at a fixed failure pattern. Each undetermined
// table cell belongs to a class of cells forced equal by successful triples.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;

constexpr int N=12, M=70;
using Byte=uint8_t;
struct State {
    Byte parent[M], val[M], todo[M], lim, pos;
    int root(int i) {
        while(parent[i]!=i) i=parent[i];
        return i;
    }
    // Only representative ids matter. Join a known class to an unknown one
    // by queuing all addresses in the latter (members found by a short scan).
    bool join(int a,int b,int size) {
        a=root(a); b=root(b);
        if(a==b) return true;
        if(a>b) swap(a,b);
        if(val[b]) {
            if(val[a]) return val[a]==val[b];
            swap(a,b);
        }
        if(val[a]) {
            for(int t=N;t<size;t++) if(root(t)==b) todo[lim++]=t;
        }
        parent[b]=a;
        return true;
    }
    void choose(int t,int v,int size) {
        t=root(t);
        assert(!val[t]);
        for(int i=N;i<size;i++) if(root(i)==t) todo[lim++]=i;
        val[t]=v+1;
    }
};
struct Problem {
    int m=0, size=N, id=0;
    int cell[N][N]{},cost[N][N][N]{},x[M]{},y[M]{},priority[M]{};
    vector<array<int,4>> bad;
    long long nodes=0, count=0;
    string rows;
    void init(string line) {
        stringstream ss(line);
        string word;
        ss>>id>>m>>word;
        assert(word=="check" && m<=10);
        for(int i=0;i<m+2;i++) {
            cell[i][i]=i;
            cell[i][m]=cell[m][i]=i;
            cell[i][m+1]=cell[m+1][i]=m+1;
        }
        for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) {
            x[size]=i; y[size]=j;
            cell[i][j]=cell[j][i]=size++;
        }
        int sum=0;
        auto mark=[&](int a,int b,int c,int w) {
            sum+=w;
            bad.push_back({a,b,c,w});
            int z[]={a,b,c};
            for(int i=0;i<3;i++){
                int u=z[i],v=z[(i+1)%3],r=z[(i+2)%3];
                assert(u<m && v<m && r<m);
                cost[u][v][r]=cost[u][r][v]=w;
                if(u!=v) priority[cell[u][v]]+=8;
            }
        };
        while(ss>>word) {
            int a=word[1]-'0',b=word[2]-'0';
            if(word[0]=='B'||word[0]=='A') {
                mark(a,a,b,1);
                if(word[0]=='B') mark(b,b,a,1);
            } else mark(a,b,word[3]-'0',word[0]=='T'?2:3);
        }
        assert(sum==8);
    }
    bool propagate(State& s) {
        auto get=[&](int a,int b) {return int(s.val[s.root(cell[a][b])])-1;};
        while(s.pos < s.lim) {
            int t=s.todo[s.pos++],a=x[t],b=y[t],v=get(a,b);
            assert(v>=0);
            // (ab)c is now the address vc. Join it to the other addresses
            // when the relevant inner pair has a fixed value.
            for(int c=0;c<m;c++) {
                if(cost[a][b][c]) continue;
                int u=get(a,c),w=get(b,c);
                if(u>=0 && !s.join(cell[v][c],cell[u][b],size)) return false;
                if(w>=0 && !s.join(cell[v][c],cell[w][a],size)) return false;
            }
        }
        for(auto [a,b,c,w]:bad) {
            int v[3]={a,b,c},t[3]={-1,-1,-1};
            bool full=true;
            unsigned mask=0;
            for(int i=0;i<3;i++) {
                int p=get(v[(i+1)%3],v[(i+2)%3]);
                if(p>=0) {
                    t[i]=s.root(cell[p][v[i]]);
                    int z=s.val[t[i]];
                    if(z) mask|=1u<<z;
                    else full=false;
                } else full=false;
            }
            int n=__builtin_popcount(mask), goal=w==3?3:2;
            if(n>goal || (full && n!=goal)) return false;
            if(t[0]!=-1 && t[0]==t[1] && t[0]==t[2]) return false;
            if(w==3) for(int i=0;i<3;i++) if(t[i]!=-1 && t[i]==t[(i+1)%3]) return false;
        }
        return true;
    }
    void solve(State s) {
        ++nodes;
        if(!propagate(s)) return;
        int t=-1, score=-1;
        for(int i=N;i<size;i++) {
            if(s.val[s.root(i)]) continue;
            int hint=priority[i];
            for(int j=0;j<m;j++)
                hint+=(s.val[s.root(cell[x[i]][j])]!=0)+(s.val[s.root(cell[y[i]][j])]!=0);
            if(hint>score) { score=hint; t=i; }
        }
        if(t<0) {
            ++count;
            for(int i=N;i<size;i++) rows+="0123456789ab"[s.val[s.root(i)]-1];
            rows+='\n';
            return;
        }
        for(int v=0;v<m+2;v++) {
            State next=s;
            next.choose(t,v,size);
            solve(next);
        }
    }
    void run() {
        State s{};
        for(int i=0;i<size;i++) {
            s.parent[i]=i; s.val[i]=i<N?i+1:0;
        }
        solve(s);
    }
};
int main(int argc,char**argv) {
    assert(argc==3);
    int lo=stoi(argv[1]),hi=stoi(argv[2]);
    ifstream f("patterns16.tsv"); assert(f);
    vector<string> tasks;
    string line;
    while(getline(f,line)) {
        int id=stoi(line);
        if(id>=lo && id<=hi && line.find("check")!=string::npos) tasks.push_back(line);
    }
    reverse(tasks.begin(),tasks.end());
    #pragma omp parallel for schedule(dynamic)
    for(int i=0;i<(int)tasks.size();i++) {
        Problem p;
        p.init(tasks[i]); p.run();
        ofstream out("tmp/all/"+to_string(p.id)+".txt");
        assert(out);
        out<<p.rows; out.close(); assert(out);
        #pragma omp critical
        cout<<p.id<<" "<<p.m<<" "<<p.count<<" "<<p.nodes<<endl;
    }
}
