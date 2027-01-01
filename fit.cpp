// Finite implementation. Standard input supplies a grant bit with the current
// fact, plus one external word. No trace, RNG state or answer list in the index.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>
using namespace std;
using u64=uint64_t;
template<unsigned Bytes> struct Packed {
    using Page=array<uint16_t,Bytes/2>;
    static_assert(sizeof(Page)==Bytes);
    array<unique_ptr<Page>,16> pages;
    unsigned held=0,used=0;
    void grant(){
        assert(held<pages.size());
        pages[held++]=make_unique<Page>();
    }
    uint16_t &at(unsigned i){assert(i<held*(Bytes/2));return (*pages[i/(Bytes/2)])[i%(Bytes/2)];}
    bool add(unsigned s,unsigned i,unsigned z){
        assert(s<2 && i<3 && z<4096);
        unsigned key=s*4096+z, j=0;
        while(j<used && (unsigned(at(j))>>3)!=key)++j;
        if(j==used){
            if(used==held*(Bytes/2)) return false;
            at(used++)=uint16_t(key<<3);
        }
        assert(!(at(j)&(1u<<i)));
        at(j)|=uint16_t(1u<<i);
        return true;
    }
    unsigned select(unsigned s,unsigned mask,unsigned r){
        for(unsigned j=0;j<used;++j){
            auto v=at(j);
            if((v>>15)==s && (v&7)==mask){
                if(!r)return ((v>>3)&4095);
                --r;
            }
        }
        assert(false);return 0;
    }
    struct Answer{u64 n=0;array<int,4> names{{-1,-1,-1,-1}};};
    Answer draw(u64 word){
        unsigned h[2][8]={};
        for(unsigned j=0;j<used;++j){auto v=at(j);++h[v>>15][v&7];}
        Answer a;
        for(unsigned i=1;i<=7;i++)for(unsigned j=1;j<=7;j++)
            if(i&j)a.n+=u64(h[0][i])*h[1][j];
        if(a.n==0)return a;
        auto find=[&](u64 rank,int pos){
            for(unsigned i=1;i<=7;i++)for(unsigned j=1;j<=7;j++)if(i&j){
                auto count=u64(h[0][i])*h[1][j];
                if(rank>=count){rank-=count;continue;}
                a.names[pos]=select(0,i,unsigned(rank/h[1][j]));
                a.names[pos+1]=select(1,j,unsigned(rank%h[1][j]));
                return;
            }
            assert(false);
        };
        if(a.n==1){find(0,0);return a;}
        u64 r=word%(a.n*(a.n-1)),i=r/(a.n-1),j=r%(a.n-1);
        find(i,0);find(j+(j>=i),2);
        return a;
    }
};
template<unsigned B> void run(unsigned length){
    Packed<B> a; a.grant();
    bool ok=true;
    for(unsigned t=1;t<=length;++t){
        unsigned yes,s,i,z;u64 word;
        cin>>yes>>s>>i>>z>>word;
        assert(cin && yes<2);
        if(!ok)continue;
        if(yes)a.grant();
        ok=a.add(s,i,z);
        if(!ok){cout<<"overflow "<<t<<" "<<a.used<<" "<<a.held<<"\n";continue;}
        auto d=a.draw(word);
        cout<<d.n;
        for(auto v:d.names)cout<<" "<<v;
        cout<<"\n";
    }
    cout<<"end "<<a.used<<" "<<a.held<<" "<<sizeof(a)<<"\n";
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    unsigned b,n;
    while(cin>>b>>n){
        if(b==512)run<512>(n);
        else {assert(b==256);run<256>(n);}
    }
}
