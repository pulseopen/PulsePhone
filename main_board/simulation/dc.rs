use std::io::Read;
fn main(){let a:Vec<String>=std::env::args().collect();let mut d=vec![];std::fs::File::open(&a[1]).unwrap().read_to_end(&mut d).unwrap();
 let rs:f64=a[2].parse().unwrap();let p=d.windows(3).position(|w|w==b"\n#\n").unwrap();let hd=String::from_utf8(d[..p].to_vec()).unwrap();let m=&d[p+3..];
 let mut ls=hd.lines();let f:Vec<f64>=ls.next().unwrap().split(' ').map(|x|x.parse().unwrap()).collect();let(w,h,g)=(f[0] as usize,f[1] as usize,f[2]);let n=w*h;
 let mut id=vec![u32::MAX;4*n];let mut inv=vec![];for i in 0..4*n{if m[i]==1{id[i]=inv.len() as u32;inv.push(i)}}
 let nn=inv.len();let mut ed:Vec<(u32,u32,f64)>=vec![];let gs=1.0/rs;
 for &i in &inv{let x=i%n%w;let y=i%n/w;if x+1<w&&id[i+1]!=u32::MAX{ed.push((id[i],id[i+1],gs))}if y+1<h&&id[i+w]!=u32::MAX{ed.push((id[i],id[i+w],gs))}}
 let pt=|s:&str|->(usize,usize){let v:Vec<usize>=s.split(':').map(|x|x.parse().unwrap()).collect();(v[0],v[1])};
 // nearest copper cell to a point on a layer
 let near=|l:usize,x:usize,y:usize|->Option<u32>{let mut b=None;let mut bd=26;for dy in -4..=4i32{for dx in -4..=4i32{let q=dx*dx+dy*dy;if q<bd{let(xx,yy)=(x as i32+dx,y as i32+dy);if xx<0||yy<0||xx>=w as i32||yy>=h as i32{continue}let k=id[l*n+yy as usize*w+xx as usize];if k!=u32::MAX{bd=q;b=Some(k)}}}}if bd<=(0.31/g*0.31/g) as i32+1{b}else{None}};
 let mut vias=vec![];let mut dir=vec![false;nn];let mut rhs=vec![0f64;nn];let mut sinks=vec![];
 for l in ls{let f:Vec<&str>=l.split_whitespace().collect();if f.is_empty(){continue}match f[0]{
  "V"=>for s in &f[1..]{let(x,y)=pt(s);let c:Vec<(usize,u32)>=(0..4).filter_map(|l|near(l,x,y).map(|k|(l,k))).collect();
    let z=[0.0,0.2,1.3,1.5];for k in c.windows(2){let len=z[k[1].0]-z[k[0].0];let r=1.72e-8*len*1e-3/(3.1416*0.3048e-3*20e-6);vias.push(ed.len());ed.push((k[0].1,k[1].1,1.0/r))}},
  "S"=>for s in &f[1..]{let(x,y)=pt(s);let k=near(0,x,y).unwrap() as usize;dir[k]=true;
    let r=(0.12/g) as i32;for dy in -r..=r{for dx in -r..=r{let q=id[((y as i32+dy)*w as i32+x as i32+dx) as usize];if q!=u32::MAX{dir[q as usize]=true}}}},
  "L"=>{let i:f64=f[1].parse().unwrap();let c:Vec<usize>=f[3..].iter().map(|s|{let(x,y)=pt(s);near(0,x,y).unwrap() as usize}).collect();for &k in &c{rhs[k]+=i/c.len() as f64}sinks.push((i,f[2].to_string(),c))}
  _=>{}}}
 // csr
 let mut deg=vec![0usize;nn+1];for e in &ed{deg[e.0 as usize+1]+=1;deg[e.1 as usize+1]+=1}for i in 0..nn{deg[i+1]+=deg[i]}let mut pos=deg.clone();let mut col=vec![0u32;2*ed.len()];let mut val=vec![0f64;2*ed.len()];let mut dg=vec![0f64;nn];
 for e in &ed{let(i,j)=(e.0 as usize,e.1 as usize);col[pos[i]]=e.1;val[pos[i]]=e.2;pos[i]+=1;col[pos[j]]=e.0;val[pos[j]]=e.2;pos[j]+=1;dg[i]+=e.2;dg[j]+=e.2}
 // keep only what is connected to the source
 let mut seen=dir.clone();let mut st:Vec<usize>=(0..nn).filter(|&i|dir[i]).collect();while let Some(i)=st.pop(){for k in deg[i]..deg[i+1]{let j=col[k] as usize;if !seen[j]{seen[j]=true;st.push(j)}}}
 for s in &sinks{for &c in &s.2{if !seen[c]{println!("UNREACHED {}",s.1)}}}
 let fr:Vec<bool>=(0..nn).map(|i|seen[i]&&!dir[i]).collect();
 let mul=|x:&Vec<f64>,o:&mut Vec<f64>|{for i in 0..nn{if fr[i]{let mut s=dg[i]*x[i];for k in deg[i]..deg[i+1]{let j=col[k] as usize;s-=val[k]*x[j]}o[i]=s}}};
 let mut v=vec![0f64;nn];let mut r:Vec<f64>=(0..nn).map(|i|if fr[i]{rhs[i]}else{0.}).collect();
 // SSOR preconditioner
 let prec=|r:&Vec<f64>,z:&mut Vec<f64>|{let om=1.9;for i in 0..nn{if fr[i]{let mut s=r[i];for k in deg[i]..deg[i+1]{let j=col[k] as usize;if j<i{s+=val[k]*z[j]}}z[i]=s*om/dg[i]}}
   for i in 0..nn{if fr[i]{z[i]*=dg[i]*(2.-om)/om}}for i in (0..nn).rev(){if fr[i]{let mut s=z[i];for k in deg[i]..deg[i+1]{let j=col[k] as usize;if j>i{s+=val[k]*z[j]}}z[i]=s*om/dg[i]}}};
 let mut z=vec![0f64;nn];prec(&r,&mut z);let mut pp=z.clone();let mut ap=vec![0f64;nn];let mut rz:f64=(0..nn).map(|i|r[i]*z[i]).sum();let r0:f64=r.iter().map(|x|x*x).sum::<f64>().sqrt();let mut it=0;
 loop{mul(&pp,&mut ap);let al=rz/(0..nn).map(|i|pp[i]*ap[i]).sum::<f64>();for i in 0..nn{v[i]+=al*pp[i];r[i]-=al*ap[i]}it+=1;let e=r.iter().map(|x|x*x).sum::<f64>().sqrt()/r0;if e<1e-6||it>6000{println!("cells {} its {} res {:.1e}",nn,it,e);break}
  prec(&r,&mut z);let rn:f64=(0..nn).map(|i|r[i]*z[i]).sum();let be=rn/rz;rz=rn;for i in 0..nn{pp[i]=z[i]+be*pp[i]}}
 for s in &sinks{let mx=s.2.iter().map(|&c|v[c]).fold(0.,f64::max);let av=s.2.iter().map(|&c|v[c]).sum::<f64>()/s.2.len() as f64;println!("  {:6} {:.2} A  drop avg {:.1} mV  worst pin {:.1} mV",s.1,s.0,av*1e3,mx*1e3)}
 let pw:f64=ed.iter().map(|e|{let d=v[e.0 as usize]-v[e.1 as usize];d*d*e.2}).sum();println!("  heat in copper {:.3} W",pw);
 let mut mv=(0f64,0usize);for &k in &vias{let e=&ed[k];let i=((v[e.0 as usize]-v[e.1 as usize])*e.2).abs();if i>mv.0{mv=(i,inv[e.0 as usize]%n)}}println!("  busiest via {:.2} A at ({:.1},{:.1})",mv.0,101.0+(mv.1%w) as f64*g,26.0+(mv.1/w) as f64*g);
 // current density, averaged over 0.5 mm windows, away from pads: report top places
 let mut jx=vec![0f64;4*n];for i in 0..nn{let q=inv[i];let x=q%n%w;let y=q%n/w;let mut a=0.;let mut b=0.;if x+1<w&&id[q+1]!=u32::MAX{a=(v[i]-v[id[q+1] as usize])*gs}if y+1<h&&id[q+w]!=u32::MAX{b=(v[i]-v[id[q+w] as usize])*gs}jx[q]=(a*a+b*b).sqrt()/g}
 let k=(0.5/g).round() as usize;let mut top:Vec<(f64,usize)>=vec![];for l in 0..4{for y in (0..h-k).step_by(2){for x in (0..w-k).step_by(2){let mut s=0.;let mut c=0;for yy in 0..k{for xx in 0..k{let q=l*n+(y+yy)*w+x+xx;if id[q]!=u32::MAX{s+=jx[q];c+=1}}}if c*2>k*k{top.push((s/c as f64,l*n+y*w+x))}}}}
 top.sort_by(|a,b|b.0.partial_cmp(&a.0).unwrap());let mut out:Vec<(f64,usize)>=vec![];for t in top{if out.iter().all(|o|{let(a,b)=(t.1%n,o.1%n);let dx=(a%w) as f64-(b%w) as f64;let dy=(a/w) as f64-(b/w) as f64;(dx*dx+dy*dy).sqrt()*g>4.}){out.push(t);if out.len()==5{break}}}
 for o in out{println!("  density {:.2} A/mm layer {} at ({:.1},{:.1})",o.0,o.1/n,101.0+(o.1%n%w) as f64*g,26.0+(o.1%n/w) as f64*g)}
 if a.len()>3{let mut o=vec![0f32;4*n];for i in 0..nn{o[inv[i]]=v[i] as f32}let by:Vec<u8>=o.iter().flat_map(|x|x.to_le_bytes()).collect();std::fs::write(&a[3],by).unwrap()}
}
