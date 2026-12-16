#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <cmath>
using namespace std;
using Tri=array<uint32_t,3>;
struct Face { unsigned char n; char index[12]; };
int main(int argc,char**argv){
 ifstream in(argv[1],ios::binary);
 string s; unsigned nv=0,nf=0;
 while(getline(in,s)&&s!="end_header"){
 if(s.rfind("element vertex ",0)==0) nv=stoul(s.substr(15));
 if(s.rfind("element face ",0)==0) nf=stoul(s.substr(13));
 }
 vector<array<float,6>> v(nv); in.read((char*)v.data(),24ull*nv);
 vector<Tri> f; f.reserve(nf);
 vector<unsigned> p(nv), counts(nv); iota(p.begin(),p.end(),0);
 auto root=[&](unsigned a){while(p[a]!=a){p[a]=p[p[a]]; a=p[a];}return a;};
 for(unsigned i=0;i<nf;i++){
 unsigned char n;Tri t; in.read((char*)&n,1);in.read((char*)t.data(),12);
 if(!in||n!=3||*max_element(t.begin(),t.end())>=nv)return 2;
 if(t[0]==t[1]||t[1]==t[2]||t[0]==t[2])continue;
 f.push_back(t); p[root(t[1])]=root(t[0]);p[root(t[2])]=root(t[0]);
 }
 for(auto t:f)counts[root(t[0])]++;
 auto stats=counts;sort(stats.rbegin(),stats.rend());
 cout<<"Components "<<count_if(stats.begin(),stats.end(),[](auto x){return x>0;})<<" largest:";
 for(int i=0;i<20&&stats[i];i++)cout<<" "<<stats[i];cout<<endl;
 for(unsigned c=0;c<nv;c++)if(counts[c]){
 array<float,3> lo={INFINITY,INFINITY,INFINITY},hi={-INFINITY,-INFINITY,-INFINITY};
 for(unsigned i=0;i<nv;i++)if(root(i)==c)for(int k=0;k<3;k++){lo[k]=min(lo[k],v[i][k]);hi[k]=max(hi[k],v[i][k]);}
 cout<<counts[c]<<" bounds";for(int k=0;k<3;k++)cout<<" "<<lo[k]<<":"<<hi[k];cout<<endl;
 }
 vector<uint64_t> edges; vector<unsigned> remap(nv,UINT32_MAX);
 unsigned kept=0, used=0;
 for(auto t:f)if(counts[root(t[0])]>=10000){
 kept++;
 for(int k=0;k<3;k++){unsigned a=t[k],b=t[(k+1)%3];
 if(remap[a]==UINT32_MAX)remap[a]=used++;
 edges.push_back((uint64_t(min(a,b))<<32)|max(a,b));}
 }
 sort(edges.begin(),edges.end());size_t boundary=0,nonmanifold=0;
 for(size_t i=0,j;i<edges.size();i=j){
 for(j=i+1;j<edges.size()&&edges[j]==edges[i];j++){}
 boundary+=j-i==1;nonmanifold+=j-i>2;
 }
 cout<<"Kept "<<kept<<" / "<<nf<<", boundary edges "<<boundary<<", non-manifold edges "<<nonmanifold<<endl;
 if(argc<3)return 0;
 ofstream out(argv[2],ios::binary);
 out<<"ply\nformat binary_little_endian 1.0\nelement vertex "<<used<<"\nproperty float x\nproperty float y\nproperty float z\nproperty float nx\nproperty float ny\nproperty float nz\nelement face "<<kept<<"\nproperty list uchar int vertex_indices\nend_header\n";
 vector<unsigned> order(used);
 for(unsigned i=0;i<nv;i++)if(remap[i]!=UINT32_MAX)order[remap[i]]=i;
 for(auto i:order)out.write((char*)v[i].data(),24);
 for(auto t:f)if(counts[root(t[0])]>=10000){
 out.put(3);for(auto &a:t)a=remap[a];out.write((char*)t.data(),12);
 }
 return out?0:3;
}
