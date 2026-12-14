#!/usr/bin/env python3
"""Offline, guarded deployment: validated 1,147 baseline plus 80 audited records."""
import argparse, base64, fcntl, gzip, hashlib, json, os, re, stat, sys, tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

BASE='https://msdsmoa.com/'
PREVIOUS_SHA='8d9da930bff4c5ec517a53010943da5fd653062a0a8da6ebdd9d521f14fd58ef'
STAMP='<!-- moa-industrial-20261215-v1 -->'
JS_ANCHOR="const query = document.querySelector('#query');"
INDEX='index.html'
MDIR='manufacturers.html'
SITEMAP='sitemap.xml'
PAYLOAD='ABzY8000000t4-x{cjZ4-RS?7Q6wXfGWL0Y=@qKhF98~269Y}tszPUG&X_IsuCLb)ajRA&F^C7q4LpTHQj_aEB?Tg?`T}Vj$<-tEU+Hh`?Ei4jnO(1Ec4uF_UfXNyi3se@IWv1^=JS0!FW>XKw-$<5OK<(;SHF9!pyu>jKY8ny`T2Kdi@uYabO{D;z5SN{Sow=t1%7dEUKN&2QTfib@^{yx&1>bqZ$v+CnzGW;{QPWQFPOsP(O))Cw61Y!p*U-QH~RD4@{0}U&G&yRfBM>a^XmII8~+h~eb>~SU&t31@{7xtW)_M|^S0{EN72hi<-fi#)z-@YSTWV2$M>SA_oB7cxLtw0V7;A73$y0y<;BJM(oaT4u3o)59L)Kb_1v&u9KNzJQo3B69|_c=8d;j3EvjGy0Vse36at8eyhI2C!}CFCu4I}qlP`3<*i5k)l&XJU`Y5lj4$ohn|7rZSP&|nQHCGCXem*c4s-EorHa{PlXX~nhX|ih?z<_`}eoEe4zEsK=?XTMN)S|sNTf+syjq8~5C4H%00!#^X0Wu{Y>4n;<sPfevb6{2#W|q{9t$3vvKdPm|;(~pJ?@rq%trjnv&+`k#V98%BjcA`k9B4@d522@}2L*&2vEj>$bF-#?p&0+Bd0Elz$4>OwCzb!a=~VvDqv-ML=;^iS;oWFu)rp>d60O~HqKE5mUapt#J}Te3AHUx9Rr9i6RPNjzcB1cBquXn>mtKCgVa_i<-ZU@QDc^n;tv#qbcx0~UL=SF7kM9hdAD&ZJVzx%+RADJJd@e2M1vgN7Zh5IN<JxDM_torHJA-^_epW4CDixO&{6vdu%`p6w|8l2xKcxe>q2Iq<7r$wj0Fq0HUHw3l7?eNzkMh$eDM5_>`&s4s=V|#f;%9Egy#MIa7fw@!&f-@Sr+PblRjRU>mMgzloL$uZWh(`9CBy%MJwdgSoTlmtp<s+cDm|Y{L_J?i1u+XbmaXNXSqczv0dXNtNx{w~fMehR!C5FJgam0sp(YU1EwZvftlwOZ{51l>#~Of$4-5bhaXWSb1owLZg8GuvP-#fHGzt<2R6wADg8;%uekhqApwM8!jY_0C@H7th4~Xc~_2|Z(<5TE_GxhQEj4mYD$SP|#pQh5o>u=VtMYqzhR35CF*Il{wqcO1c;siL&<*{w=1s=`?atU#HouA~9G)R}PlxDWfYkpCW1jVZbYp91+Y5u2PJ~#=Fh51>1a{J~lHMg`Cc8QDI>o0jD=9%YxJrW!4tzW>$yi57u<C8`$iDRWpi_7!+r1|%XUcOpf2u>cGHvpZ431V|OW1*=*ZtFkP$ZBSdZCaV76@d(nQEc9K%P|v*haU9&(DMbOI3zUmqy+6bzEWJ!$}P=nKd)xp8CB{F(8joax?cJ6e&w?j`vS+z8%#2tT|AIjLquFGTv?|&aiB-2Gwy!x@MZw@hBxepH{4geeL$_(pm0cmRoOnJT4>=P0N#~{FUsFOJAPW9a8B#l{L);4?X0rF)YpUnm&&BRP8{hC?d_Z2OQ1<tK+_NeiZP#r$YWtB1oVB)J<=`&L(~P*MJxkiVuLe4cL{L-u_hkjjEMkK?uQtnAb|1!AkLkcPGDR8HjtoJo7Tc5?Uqb)kxN4p<3o}T$+4k{+|Vc;%8lD2!hDuP6JtX{3`r3efgu6nBe|g*>6@Fud(y+0cGAOfjn+;wvq;CfdRI{s<Ho;G5@8Jp2(Xl#^Ux0t!nt^Ow{m-<yk;yXI!#VE6N{IZXLUg*9gNmh22>Zjg1RuFiMPJ@M!SVq@*xRgz(<Eh4cDVXIm7i>^@$v;EHD6j^GSF|pM>wLPeO!;6q3ftRy6RS)I?*(JhGosv9~<~TU{0iC;KbnZ)!HLO12%pdTZJ>M}FPD|Dx8z5T9D3oVtWn{g3oxZhQ+}^(=JkszA7gZw3oSLyD9ZO;OS0FVy(l`VrSW5I1$9?)nTGaS9nH(nEnKl<*}{$VW8PG~9!b%!wY{dGqRtQ+c#mdGNfZzDy+IATZ?QrX3^nZ6dZV&u-SWUp<feS=XOczPOt@J3aXD*Y)z}>(M{&m;d@Ada#lvx}mUVo%<e)<8%8h^+0VsBP(xS-idCnI_JjUaVmH2M2|P^V8`P}j=5;uV|@E@`PGVT#UEE&dnc+?(u<|x*?b|;MnBGtxFd5q$g7c=*`lXrN7TIXN6e2eUal&Ikp*3CiaVS47SzIWm0jzYLhGE?sJw(2beHBWt-;7#{$r~{;z}+AuJKe|7a?Xu02wG<wcrZiy3Cz3muRKH2eqLIO8^L@TY4Tckzom%Ya|_e`-`|)`t2#Ekfdau8A5xo1_+W+QYIAwR5G6eLPMX4_SPVN=GCXVuW}CmfUCmF!5_HnP1-ZAG3YW6kG{-9919Z%T-L-14zAp{Zfr~0mmOta?z`-Z0EB^1RB9f=P;e0jT0kG|uk2UlwAO2$TX4XzeH?#)Mo5jgj;h%cjRIH~`JJEIeI&I{vMt#ml5N+1+LD**5yK+jt`Qd<!~(;aYegeQ+7N7{#r%em9c-jTvV9QgezmccBoo$2lH(ew?m7GWt%d^Ql5I)GJxMa9UZ8{s5b+i8q0viFl7Nr{k>sa0WBc1Al|#-XN_^>3xOaE8fs=PAj<hYWi<MhITc7IkWn|FY|3I4c?%Ul`FYu0ffp=-)u`P*1@@>7qd(sP>F=!M5g%D}LJzr8vm@m{p=mpof<lh+oyylDNrcX^xzU@p;yfb~~)Wme|!o;|9_RRYi&y1gF)&e^^cfe%+T(z^ipE4g0dSRZ?*}BJul(>+)^9B-E6@r9CRSPr4g1ewYBh-4qiki9J|6a-mt_y`bZ=S#bS^ix&xP`a_(8-~%)=0SlBzvNyZ~?A%_->0k6g|m17EBR^IrXt*f%IU=10|I{2zjrKs~VF{jX!=`cVq3lI%n`~Iyve#odWl=u31AH??N)DR=j0PTiI=jI@xWCx{u7ci(wxkbB-CtJYc>?7=r-o05Q(_KKt`2*V}m8-38@4I&08m8KI-y*Jixi#*o+C@<0l6+oraVW<+rZX|C4jLYfhD?GlE5MCV9A<8y<6^3eA=5<Cn7gaZFy``D{;TC=#eXB-ccYE+HkFzIZu`*giQ(*QuyBj4MONgU^5NVbioai7ht4{V=%$0oP3@4RDN&UyFtT~sI9ZEFPDlSc3f@|3S72MC8MP(p=TDIf2zMu^3?D!1v$`^m!t7fqvnd)p8gBwd0trbi!8bPAyfK@l0Sm^t05R)I0@ByZIk9Rp)1rHH4dq%AOny$y3q5t_FQ1H_FfR-rGo#35k^V}hGyuBl|;#E#&-5j*07fe|}k04I3R#4gpUR$@m%C$Wob^elFuw>TD2BC%%D2pka_LZ&E}zITwGZ)+cRAjPil)~?l3po7AjTf7I()}>n2Qs`hup-ZnfGCzlQ&<Whzpbvq-^Q3?tW;~EIkiHSVkkNe=y2|~P@;9rMJ9m@Ij1tENPS7as`yh>LR4E%2IkQ01L9=bCMzxf(jzcYUH$yGG2^k9*3n`P30LicixeO%Za(^vb`5!lp@hX4%sB&wg{Oz-Zs5O_g5V+{8=Z-ai556qF*fiefL5LpgyXY|iT_RmFD8fe!=Wx)3FV(14!iPFdTCUbenK<Caz37eICo-PylpY=-y$y5v8V3v-%ceZeLf}*C0W89O6}}7kMODZz&Dj(OmzRTu;>Y<wJI5=x*DIf0E8kjiqDS8va&3;4$FB{Y<!>Gvo{glK&&eqcyS+|LjNX0E=(lt}BqJ5Zn3lhLRu%BpO2Dx~8sBJg6;Ar><f5D%iFqSDn6Sn{@@@8-3!Bp>`Nh&)F_G-(>b&b03yZq2SWBH0ivk$|a^$`9<L57JJ>Ve(l8@MY9YUh|*oKg7ms_dv7cEF1+jL5?;JNuiSRDE3TroIl?qq4sH00QlUDpOh(<-h8QQ5Ln+X4~4!VcolYN3v4WUEy=*i%#nK}e}$n)%c;jY^^F9gc~0Q7w3^KByCR#Z)cdQuT;a{^S3%*@diDzUFMnPpq`xY+QTuYBQm>AKrB;_srq-;aH!;XzivGt*w^7dv4FIUdV|a-Y}rsD^+fMA7A#hv17K>kY9dzv+`&oPIa`g9)0uLdG|eN8et7W6FtKIc=`5|@?Temdyw@*b$dy@G<9z5>_l$TWv0@2QqeRP)HFxN@wx-BamU8U5AU`etFb;rw6YPcJ*Z|rOF9XO3mpIX`4hcsj%2p7-$1vi(P=#q6bm!I$roxeJ2&DPx<~SJGb78oIFpY*%>iseJR|ij7Z_z;#GE!_&a={=VdIR0iCmDL0F1KiURR0GvIYI4lIzcEBcp|xR^n~~J|e>a1tEkOguY~20T}XTao-l_@)uu5PgiQn-T+sVi}I`2Z(d(3zuFkCxm?j_pKQM+i)!OL-pV^>6OOHJnuxDe`m`*G-17S3A2(M>2;_b@u!T&ukf>~VIuz1`+=eFiE=#z7vSbI~p$lp2C9ZoVJ)RUy7=M*<EwLW}t~m4*mVJ>PQ)cP=uj`H}w=energ=ZMe);QbdnpwiemFt<dp|$tK#(FmacFCx{O9Lf2o4G1*iAIIce+Wx=uV~3jN>BIOQOu)?Sl@5@gR^8QZdG~P!K8X$^Wqrz1asF9DRM=_-rxPFTbpET_0x1EUn4W_=oP9$)8P(U6`77V;wv(ofau`SAV)^lY@NmH{*2nCROQc{QKr=f8=TzOE<gy8Od&!^?dQ;<yr)#3nOv9kBK<n$LLTF4~eljWrz7pMt<rW>6j@lEW?xOq#t5P02|aDOGR5Y2}hi(!-idPg3jy|x%=9Lj8z>r*FvM{V<Y|P2$1wD_*?haLg+b%kc9~2&<{Be6vUWuq{2+0pUoGp#Mw^F6^db)w`o5v%@<3HmkPy#Z|<v>#U+(~cRP-XZa;C#FIOtJHfz~x%j<u(K~UU{_ocBtMjE4+&&vO}=3JaUYfG#-y1nXDZmd;4S+@~V^!3f?Pv)N=Uspc6X@v024;$uMwJf)(D9o|_AzwWo?k&acK{vXZ52coAgaR>|$Y8Sdy<?sbQ_tH;O4E+nRyqJ!pV`((Ij`cpZReW0e`F$vg)s3h8oiTRFzuB8zEOSp|Em@yo1l7STSYtNJJ+Ib*0b}?c9{n?(E-)eye2WCA`lcw?0G>5Le3QAOt5;N;&y`E+RN)+(WboH?oe)^ho|A;-Lb<50i8r<+!pi<6f4!!oUNzaNQt7<NP|bQP(CLV2ZDHhfO!@rd|x3U5ag1S)V_Dlnhb&ZA5MDbr1qSfM(Z^dUZ{{!7RnDH(>UNk$YC=mwF~SYDHtU=iNAHE1f%_DgvV2MX{(HB2p%?6;z!+-h7$o95N4b<tWn^pfCLx<iJC#dXkRgbn4}a+?R!U5OuYk8C;~!Pau*#P#Zr6Tjl9TE`V4A6^gTqG=V9S_z9%yLl-dRMoS4+Qvg4EJgfp36Tqsua!`CyiBW{;A%S1-@?IZ2;DB>1*6uZiQ*&&B!2ex`od70xjaitAAnT<b@m_$QJ?tiY!tt^-LST*fsHL+zf)nzUFWmX~~1QdrN;3mZMm~X;M1p*9ouPG&4rP9Pr>kJzy+Ea#GEq7iifBX8)t0%{E3n!eMU0B|bu)4NVzj^I`dz{H(#Mv+_NZg%5hek<EC^ldku5$|q$~EYPYpD_AlG`D3jd*CRtrS|~esfJyE8(+nIsmRmbCZ)(ryWQEaK>}f?>eK?Qy)ye?To5YGHr2(Y6&y9vGV5CTJ+y*(WjfXlh$r$v{AXW(O}tI)aq_}S+urltgE@LfBn#Y>#mix^7;eYV_N=V#XJJXIuyxXSu6nJ*%J>r7WU0;*GNvCYAVcFL&jW`p09{A^7_K;EyMiMe2w=lA+(Yg@9bqa^}<XZ^NX`fbA^-sQfaX`2anA!_`%7R6I<$+vmOShgI%p$f5z3PTJ3gE;A4A1x4X`Ip0{#&X{LB($t|h5%U4ya&Px_*<oVi{J|%!@>N7&6$3;J8awQQyH9hg6bNu3owwyOrI?R+4(TVc7Mk~tW!e&p}_H~QSl=lQVhes50Diwu5X@V*Cb-+X9;Xo;{7m#-Z{Aj3f*inVUb}Bq;9xIA>)qox0Myxlw(GjH^5hV#!0m6bo$pa2dcq+H2%=e4#vm>#7p5(*SFq}I-(E{?UdWV^H)=`nOc8Z*3D00YL2pa}1Gg<Eub$moo_XQ&%@+r{57nIY`0}^74`i}aUQ>QOD(-Y(EL2s&cm@(&|6XtP^R+w{;J!;8aB=!n(azrr?HShwVO^_^Qs0{NaKn^_EcYo!5L+)v{5a@zwYBu8yRSpT@Z(jb>F8XhFTX09W1-Els@GjhzxC6Wg$k`Ev9E2eYx$k3!eWamaC}h5-q~DNFJHK>Bm%^~EW8PHhFl%x_I#C|iXhnHkm@xq#cGJJoBjn<!LXHs$1g1hjB_;BZuNd*R*9Y|x@{X#!vCbja<-DUV=k0Vk$1N#mdqw$C?L-V1W?Vr7x3C+sYKApIK4g8Td}6$d-ty*Jhq|Ywqgzhfx#bk>#$^#baW247?P&=a<C-Hc1V*3xo&=0juKL|s-bs@mDUTd=#2dB48|?yb*&E$QwU-=GiV4*ahk`O7Lc4ug$RY0|-SNubwi-O6#v#_;jCaDjTB8Nt)xwN?57Nb;b3b`+cpuenat4$qJnj+ma259uph2jGr}~X|yFsAl3Wpi)j;;x7=bErg*Q7d*k2=E5dxQI^c8m+Gs211<oJt0LE_p~G(zxGnzdzoE`hI`>C~0uqQG?@l8XWIJgZDO!FOF)rxF<b~Iim`zKx<zIlH$;#!5%=~QHeL!In;W*qm$Ck2WOc+c(;1Iw~-$~k0|0K(8%~DFhGECj-)iV8v0W9AMtiUW>%HM9cMC1J2Fn&F;4fN@uNEMqZL=oBMf;`1}c=$CrEkQE3<Z$JkH#EAs?q{a893dP%^1Zb5SB2z>h1H`<tyYGNucA&e+yO@0*RA(T&ej*#$bSwW%Uam;@NP?@oivc~}zgh8&&=teXpyiPN&SRPEq+`)Xd-(DRB$VbpmZ;Vg3v(suol3iaahNb$o{?|(E&nrV%fa>pyWA6}2X{?>^$uSJhvSMIMQ@=(O+){{|W=~Ung?SX&>R1nM|!H96`@%FRLz4;C)4J(gUY?B(ZVYCKwae3CEaSp2llG_IxR~D3Q9*)=LzpkfYjP+;h8oN`c<@M*$%fIb}#0wK+7d|}eR&SvJM2Ij-%*JOa5VH!C>kDfRa%&JFujX>;8b;n7jAw!L-kVf=1S1Tz^qC(5Bp4Jp5EzFt)E)BMexznUD$eE$y01*0nJxNDiw?%b$t9?4IDF7bGFrPCefqa(b!`XQkqHxHb)y{xZKE9pZPbp&+-EofAdcr6G7Ukr12!Qb-N890r>{()-|i8dcAc3vXlfXQNFqd~(vteYzG_OF9QE<$o0s>GpPx0adN#FfZAMwbG5vJYz?Y#en+kft@GqO?7n@FW>qYtNM{j=EaH7ZeqNn$EqASmz&7GP!+a~dk@tYR%ZYjPs*Ai!pJa1$WyC^FKH;VHE)3mMLnTCXMk6afNE>E5V?@x+7qR;~<gn&XKFkyt+<f_mIti!f$@w4j_g6A(zp37YrJMEqmbZk1oUsFK>zLmA;tM%z)6AfWd#^E05GZjo&V;dgbd=!2CqI>2VTij@)g|zA`J8f`QVS3?YY_}U%sZ{s#l4*6gQxxGKpopa(auzaW{*fW$#)kwfpdAuomzD}wi$!;#p!>w*_<P0~O63jQK9VrccdpsIxAA>O4;r#g|NG`@>++s~+==$vZgNK2bGE&U6>G|x-dNZWui)&I1E`vyA~9)arwHOfK#&v82p|dqiIKt@aATPXhV2myl%88&D$KZ77W%~CSk6R-03ZJ#X^&F}6C{56sC<3H_<~Ig*66$c%>3yRz<>Q<e80+#?`@~W@p>TRSfICl=0t0QZQnq$PpCUqQ}@+~D+3(YiIfd9DKiR_J0QZA8dEl=GDbVZm7(r%#puJ|dZ*_02-m<zf-vm^szMH!4g#o%QfM33ZAxouDFI6&UAj3?xwldN`daGsy*oDMBwo(1Tk&5|g`!{VEBYi0eR4$6C*7b=+o4bQ6MZ}g=z~y)8Yl^n0yrdCAmAa7;J%|z_8Wbgg+4u^=+kb{XYJ5u`-wgo4D>0*!eb%e9-?6&F~$;b)pzviexuK_&}T;!ebx>7q8<8TKhdXyfWF}#0|i4CXaxoGLrntiv7qnhv;9V&XQ9uJDEhn`^kqBr<$j{i1_6B*`ZoEUBno)S{Eq+;fv;%a(dYY%z67Ef{rbTphJO9N+My2tY>hr_m}(yb4r!O@@3do(@j*b}1K8szAP@pZB#;nzLii!*Gy1icvp?uphjN{GvjK+zaJ+K;^UCcFr}Bv%W41?9+v{~zyD44XgGbR<>y;Z%S`KPw)#zooCUftG^q_TeYo6vlNh#`pH|6(eDr}q@1Z~eGZ0aya)ikJyKFMLYlOb$z5JT8I-N97>;;R7r0rUwVP+-qTz98*8EH4+AW-c!l3;i8Re0VRqamQ{X_tkp&_7jJ(Q_k^;Ure2w`e1xw+I~$9E_PLWUxypxiEZnv(Zkm%e(Q~LO{3b3Ct5OGNVwa0LgUu-vYrGpIg`yUq)IDmwnJr2_(61`?+{ppv=AXx3UQ5@02(m`JxTX(yfON5v%G%4{LQM}>LT|u=lEFe>}c-n*{KiBw-lnCD(>@O_}abbzpkgytT)Kb{j4*Y!fmLZ0VZq)(;UOQ8`~k`Fo3B;LYVD9=Zty~39JAmWFH5@&rDAJ!p#|f^zrNR^&g{KPn=v5#}>u=4B^XXHvMiA!fLxR2D>q5q;9xjdgvyjuyKw>ys>OU`bE}y7s~Ewl!t&u>V;T@Ap^#)1J9#@A41N9eWY>hVs85UnX}HB^UOu>{M>zSG&yZ8yL6u?Xhi>bV6}5RL1PQXRD0S_zo6}=U$ls*jNv9NCT8qn`UN@!L>l-)P9Y2-^chor05lhnfqkBx@y@i%DZs}klBzLva2rAs*kx(MM0bG`eYIhN7dz+u>u>wzLsmmfJ9X&kwQVv}ZEOmF;_PklM)Zit#`Ql<h0VLNHS7>l2UDbbzUWTle|Qk_{|?DSA;ZYWL@O>S1tBzc+#uR1alh~P3CW3foUy6gg)@^Tf_d|5t$gG2@)s*fJX=;s=*uVf3~SZh8|~i)&>tT)=+3Mv-7WCxYPQ=KE0ss-$bI4+x7Kd=^qEtqJ9?N*xXq_DvPx{E1Jh1sJb?(xU72;(rIY!=<S*YHmsbx4RZJoCWk@}n{s9XB45&!)4$;qVip9drRTHk4F82>vzo-`Tg&EuZd96xhZCgKcRs+1Xs)q{L(W%_@xO;Z$gU-}Sx5arG2{vgnx)AI(K4S6^petnnIpzV>90MUtjO3v}fcn(9+6J0+nrhoc+Mlj+Rk?FF-o82Bd$Ro9_1b1bHk^6B9&b-+-evi_=e4aSqlY)_2DOge_Vuxiepf61d2?(3=i6)cYSnFR?Gm*wzKr)IdilDxyKVXDUGuA-4ezl?4cN^l1ibS2MYQrbrsAvT>5Y6diUvZgw>yz*Elf(baf2vM_~$5V6?JosgcsFZnCad_-eRkEutTBd;1CEkvg`YeH!lJs-aI56F+oxbq*5a*^$n&?Tgrdmh<@DMN1GL`t{Dj^Z`?2c<yqzao$~*EVf#R$ukJ@T?ign~*>TsgW&-#s!3OBWEhSf48A*$2FR$FJ`t!T7T=(xsYmF_bTCR)JQ=?}uPPpgJUOb<HHjndIZ1tBk42?GzW^5st-qW@kAP5)G#@%+h2fWLubsWvSUzq&)!2m9N915beA_2mZ5M*qa=6;(ABbh*CGp>pS?fRGXT;5l+{h~aJ=WKEx*x{4vPVwzF7R;{Ji-K;(_TuzJ&OJYM_Tq&zQ<E9k3c*Fg)^^+2HWxNxi{p7689U-Zva1dkjt>F4lnRNtHsOI5K!g$_PJ9SEgtcmR{<7*fl+#P4#r$m18UNrHPP|sAzU^XTL48rEQ4iQI3KavesI|7xx|>C<ZP%|d+-ChM!;MptK((j3&7x{H40bdk-DRAh3Hq6s#CtXU6mlU02B-!e&_ob!{s0v2_X_`deu><9hl&=tC$`GAxTG8iGALZ`JR?P0JSAv@rv#0QxrE#7Ds<Yttu>nh3<8^2BP1C>UZ|y}(8o{*9tqUGvUz&BG@max=gnWitahgIvkpuyCu~(-*PQ@MytSbIz!L)8dQy3Ct^CI)yH}q=v|Ii!cAgw%80=)(zvyxX^V}~bo|1c&9|b6>>`)#h<`0r21lXX;4kSOySg|<k5Q%clSyGZk4fD9Brp~(cl7pIX)_t0awsXy7ySZk``SsZ`l`--SBY(p?(wTe^h(uB&z_~Pb-KSJ}e&C4!2>$@4kkzI+esI=dBDXcivHbac6Uv)+9X)(xj#uNejLDH*o|UHggR`zV=|EAw^?mt^FU!wg@1Ev3=}s$}Iqxo^Ky5Z<LvG9+f-MFCY{EhTnWsV}{7?k}1}qGv3=b4+gg`En-C98tp7rC0mrq$mkh3g4(}f8K0HW$#w2XYNtTEfb4m$vZ90WcCFTgfA6+x8HP%EeyB_W~*z~{T;&iM}~ol|2r8|Crp-IVX&ccR;CPW1FzbbHknB$aOWXVi#(cic56xTnU<TTQ3Zc=N-LcHCoit@35V;*MlVzjIvu>xby!daq7|i85$avr<E3L)?{7m~a{_)>)I-LA+ce?N0D${n-w%mS7ODhJYcDKq6Ftgw%oLP(X@1V0~rjN>D7!xW)Wz-@8;F-mQG`H$$Xhv%GRMH3_}3q(0mPSv(+=oDP=gdR=`MeY&32_4@CdtBxr(&v4zbgVek4bj=(U+ZnDI_mY_RmQk2mMbW;GU`Kh^y5uuAIUWR)V2}7zOi9U=XUU|DdI6-N@`P;9=kn5QNfnyWG|%MHT(J=UMB@WX9Iwq<-5Mm1-+%P@nqzd3QAB^fUw(S0Hbgw^M2|P^VzlV%__k~os<j7>?JIhEZMesA>fV3v_rEqT*ns$}-zE9~=Y5+T?z?Ao5!kXLQ}0YnpE>UwuYCF3lDoEwqL*uSocX~wDeJLS&-^oeX3RN%@$5Uf3-Q#r+UpwG9>Nit2+lCKp)#-&VNJ9W=z5Zq`33z^zPMDnl#%tfSeh%^S61We>b&clccKf6BTMs^NfZ5;cQXRyh{fhoty#nKL72R-{da2y9YD~kaNIQ6jy1-DBFiV~zEx}l@R6a3v7yoNAxZ29ksHdH52Hgl^Fa(vnBy`oG9Re@jDTzYw|8Rxv4_PwL!;F**ide)c1BLd7ehm%z<$VqAvuQPA42wv`5<$(O6IaTID|x^8RnuBLsBFzy45fwFMWg<V35_GUv}o?hMUh90{yYg!#pxq3QBIi5Ee&%I#&!%8V$8HXP(KirF?J_8WWOXhB09@J@9FM`BLe!LX_E_G!;@Fcs^xH0HO^uCJeGmPXa6g^B;#E^L>p%-zov_BNGKHANjyzAyx52-#P=S3kx11hJoiRA4tzMju`tUIS91}2}cNN>`M)huenx~L#;ziO$1_|4a5OQv32S~oQ%GI^J*<=u;K&G@eeNN7qv69JYQOx%M_Zxlb-P^1(C+H6n5HOfRO~UZ$d*y0IUj4OaK{@<3kg<p;2rY>QR0g=JnG7ke|_5NX!RpZ?Wk{tH1-eC&1%Qz{k;1ic1Ozgop_sfR7PZS|ZG_@-Xv+9kcP2_O%d{`r2j>!IXM{2RwkvP|Ue*34CbIKpw?Bo+zRuB1j30y?`ss2oI%@JoH0s!fg%-@N5ETgF3+`@HT?rcME*oY(Qf+oao23=;k9+r~G0wIe{sz<kV`tovIcal&Op7w=Bxr&gqGB7jmaR9G`A!Ux?J&3!!=BzAusDA{0JSa1ZQDwg#^2-BDTlAVjQUjRNLFqhsyG3B}<sI1J{fh4F#g4*>z*eE)lDR%l1F(j;XJ`&elReHn%v1flSF=mCs$0DUE-r!`Q4F)1iy<_p(MLLR~pFo8UuDZizZfiMWDFCY^-1VUgSa0rkz#tQntH?Au8VW>l6rWoRwAz^nRVm_1R=b0DC*jdvb=S%Ty-JksKEgL-l>0Uj`F+Y*cTez&}iytp<f!-*U4YlJ(yj8cJ-m*4Drt!*K84(-(<y5TSa8kPvFk@Cu!`YdWaqJ3^#$VZ*_y7Cf|9=cSBo49n000'
ADDITIONAL_GUARDS={'assets/detail-index-39ecacd650ed.js': '39ecacd650ed885b064aac6215e372d0121f3fb8a8402ffe108bf0312928dc3c', 'manufacturer-dyepoxy.html': '83793ba772201c26c0497b7ed65ca0b30cabb20df30043602887e3c46e7c7423', 'manufacturer-cosmo.html': 'b4426f12282ba37134281b12049c85192b2f515db563edd31ce7e734694de6e7', 'manufacturer-daemyung-chemical.html': 'cf7703ae83bfb2b3f3ca7fdf7943bac3fc4d5ce210eb1efbb0f463d6bd32e383', 'manufacturer-kukdong-oil-chemical.html': '94cd468b340c5364718133a0e55739c876d3bd15c712b0e982179ae96e10158d', 'manufacturer-aone-chemical.html': 'bb8a48138592f2fecd4f6953a93b48d116de51111e80e6a04b7b43b2f24ed1bf', 'manufacturer-kcc.html': '18778b560fd27f2f279b453e45e7251b749f74c671c5edd20080226125a9bff2', 'products/88e487637f03e0dcf1077de2.html': '538b2b61d13aa2601ab669a4ee38227d9627e2cd9773ad5208f2dfc13ff81d02', 'products/849eebf1118cc92a78f8c2a1.html': '3755d3cad127825483c87ba66e0945f018449a10b0a9f3063c864cc64e149613', 'products/db9b5458495fe82014d32909.html': 'a2bbec789c120b148f48492691d228033b47b103d892a14ee28368228c4dceec', 'assets/moa-catalog-ui-d330eaf9d1a0.css': 'd330eaf9d1a0cf02a34bda4ddab7a34292edd2da516ea12c522acba0c02b4a9e'}
ENTRY_FILES=('ppe-reference.css','site-clean.css','content-quality-v53.css','sitewide-quality-v55.css','document-actions-v56.js')
PAY=json.loads(gzip.decompress(base64.b85decode(PAYLOAD)))
ROWS=PAY['rows'];UP=PAY['up'];EXISTING=PAY['existing']
NEW_MAKERS={r['maker'].lstrip('/') for r in ROWS}-set(EXISTING.values())
DETAIL_OLD=next(k for k in ADDITIONAL_GUARDS if k.startswith('assets/detail-index-'))

def sha(b):return hashlib.sha256(b).hexdigest()
def dig(blobs):return {k:sha(v) for k,v in blobs.items()}
def exactly(t,old,new):
    if t.count(old)!=1:raise ValueError('expected one anchor: '+old[:100])
    return t.replace(old,new,1)
def asset(t,kind):
    a=re.findall(r'/(assets/'+kind+r'-[a-f0-9]{12}\.js)',t)
    if len(a)!=1:raise ValueError('invalid '+kind+' reference')
    return a[0]
def mkrow(r):
    note=r.get('notes','')
    alternate=r.get('link_type')=='official_post_nonce_download'
    label='공식 자료실에서 PDF 받기 ↗' if alternate else '국문 MSDS PDF 다운로드 ↗'
    d=r['date']
    meta=' · '.join([r['company'],r.get('display_source','공식 공개 자료')])
    date='<p>원문 개정 '+escape(d)+'</p>' if d else ''
    kw=' '.join([r['company'],r['name'],r.get('code',''),r.get('cas',''),*r.get('aliases',[])])
    return f'<article class="row catalog-item" data-search="{escape(kw)}"><div><div class="status">{escape(meta)}</div><h3><a href="/{escape(r["path"])}">{escape(r["name"])}</a></h3>{date}</div><div class="result-actions"><a class="action" href="{escape(r["url"])}" target="_blank" rel="noopener noreferrer">{label}</a></div></article>'
def doc_html(p,r,group):
    d=p.card(r)
    page=p.render(d,[x for x in group if x['path']!=r['path']][:3])
    if r.get('link_type')=='official_post_nonce_download':
        page=page.replace('국문 MSDS PDF 다운로드 ↗','공식 자료실에서 PDF 받기 ↗').replace('공식 MSDS · PDF','공식 게시글 · 첨부 PDF').replace('국문 PDF.','국문 PDF 첨부 게시글.')
    if r.get('display_source')=='현장 공개 보관본':
        page=page.replace('공식 MSDS · PDF','공급사 원본 · 현장 공개 보관본').replace('공식 자료 목록 ↗','현장 공개 자료 목록 ↗')
    return page.encode()
def normalize_js_entry(p,r,old=None):
    e=p.entry(r,old)
    e['keywords']+=' '+' '.join([r.get('cas',''),r.get('priority_group',''),*r.get('aliases',[])])
    e['detail']=r.get('display_source','공식 공개 자료')+' · 국문 MSDS'+(' · 원문 개정 '+r['date'] if r['date'] else '')
    if r.get('link_type')=='official_post_nonce_download':e['label']='공식 자료실에서 PDF 받기 ↗'
    return e

def prior_plan(p,read,matches):
    def stage(s):return s['carried']|{k:v for k,v in s['before'].items() if k.startswith('manufacturer-')}|s['after']
    def mid(i,s):return stage(s)|p.EXTRA_MUTABLE[i]|p.EXTRA_PRODUCTS
    def final(i,s):return mid(i,s)|p.FOLLOW_MUTABLE[i]|p.FOLLOW_PRODUCTS
    def stage_view(o,expected):
        d={}
        for k in (INDEX,MDIR,SITEMAP,'manufacturer-ppg-korea.html','manufacturer-ppg-ssc.html','manufacturer-hempel-korea.html'):
            d[k]=o[k] if k in o else read(k,expected[k])
        k=asset(d[INDEX].decode(),'home-search')
        d[k]=o[k] if k in o else read(k,expected[k])
        return d
    for i,s in enumerate(p.STATES):
        now=final(i,s)
        if matches(now):return {},now,now,0,0
    for mode in ('after1021','after720','prior'):
        for i,s in enumerate(p.STATES):
            current=mid(i,s) if mode=='after1021' else stage(s) if mode=='after720' else s['carried']|s['before']
            if not matches(current):continue
            core={}
            if mode=='prior':
                core=p.changes({k:read(k,v) for k,v in s['before'].items()},s['rows'],s['count'],s['inter_before'])
                if dig(core)!=s['after']:raise ValueError('earlier batch output mismatch')
            addon={}
            if mode!='after1021':
                addon=p.append_after_720(stage_view(core,stage(s)),dict(new=p.EXTRA,up=[]))
                if dig(addon)!=(p.EXTRA_MUTABLE[i]|p.EXTRA_PRODUCTS):raise ValueError('middle batch output mismatch')
            tail=p.append_after_1021(stage_view(core|addon,mid(i,s)),dict(new=p.FOLLOW,up=[]))
            if dig(tail)!=(p.FOLLOW_MUTABLE[i]|p.FOLLOW_PRODUCTS):raise ValueError('prior final batch output mismatch')
            n=126+(301 if mode!='after1021' else 0)+(len(s['rows']['new']) if mode=='prior' else 0)
            return core|addon|tail,current,final(i,s),n,len(s['rows']['up']) if mode=='prior' else 0
    raise ValueError('webroot does not match an approved prior installer state; no changes')

def updated_search(p,src,u):
    old=u['previous_url']
    # Parse only the JSON object containing the uniquely checked URL.
    pattern=r'\{(?:[^{}"\\]|"(?:[^"\\]|\\.)*")*\}'
    needle=src.find(old)
    if needle<0 or src.count(old)!=1:raise ValueError('old search URL missing or duplicated: '+u['name'])
    chunk=src[max(0,needle-6500):needle+6500]
    hits=[]
    for m in re.finditer(pattern,chunk):
        if old not in m[0]:continue
        try:j=json.loads(m[0])
        except json.JSONDecodeError:continue
        if j.get('name')==u['name'] and j.get('company')==u['company'] and j.get('url')==old:hits.append((m[0],j))
    if len(hits)!=1:raise ValueError('old search row identity mismatch: '+u['name'])
    raw,j=hits[0]
    r=dict(u,maker='/'+EXISTING[u['company']],docid=u['submission'],supplier='코스모화학주식회사',display_source='제조사 공식 공개 자료')
    return exactly(src,raw,p.js(normalize_js_entry(p,r,j)))

def overlay(p,src):
    h=src(INDEX).decode()
    a=asset(h,'home-search'); b=asset(h,'detail-index')
    if b!=DETAIL_OLD:raise ValueError('original detail index reference changed')
    search=src(a).decode()
    dbtext=src(b).decode()
    prefix='window.msdsDetailIndex='
    if not dbtext.startswith(prefix) or not dbtext.rstrip().endswith(';'):raise ValueError('unexpected detail index layout')
    db=json.loads(dbtext[len(prefix):].rstrip()[:-1])
    out={}; groups=defaultdict(list)
    for r in ROWS:groups[r['maker'].lstrip('/')].append(r)
    for r in ROWS:
        pair=p.js([r['company'],r['name']])
        if pair in db or '/'+r['path'] in db.values():raise ValueError('duplicate new detail '+r['name'])
        db[pair]='/'+r['path']
        db[p.js([r['company'],r['name'],r['url']])]='/'+r['path']
        out[r['path']]=doc_html(p,r,groups[r['maker'].lstrip('/')])
    for u in UP:
        search=updated_search(p,search,u)
        old=escape(u['previous_url'])
        new=escape(u['url'])
        path=u['path'].lstrip('/')
        page=src(path).decode()
        if old not in page or new in page:raise ValueError('cosmo detail URL mismatch '+path)
        page=page.replace(old,new)
        note=f'<p class="detail-note">제조사 원문 개정일: {escape(u["date"])} · MSDS 번호 {escape(u["submission"])}</p>'
        page=exactly(page,'</main>',note+'</main>')
        out[path]=page.encode()
        k=p.js([u['company'],u['name'],u['previous_url']]); val='/'+path
        if db.pop(k,None)!=val:raise ValueError('cosmo detail index mismatch '+path)
        db[p.js([u['company'],u['name'],u['url']])]=val
    dbbytes=(prefix+json.dumps(db,ensure_ascii=False,separators=(',',':'))+';\n').encode()
    bn='assets/detail-index-'+sha(dbbytes)[:12]+'.js'
    search=exactly(search,JS_ANCHOR,'// Industrial SDS audit: 80 verified records\nproducts.push(...'+p.js([normalize_js_entry(p,r) for r in ROWS])+');\n'+JS_ANCHOR)
    search=exactly(search,'등록 자료 47,840건','등록 자료 47,920건').encode()
    an='assets/home-search-'+sha(search)[:12]+'.js'
    if h.count('47,840')!=2:raise ValueError('unexpected homepage catalog count')
    h=exactly(exactly(h,'/'+a,'/'+an),'/'+b,'/'+bn).replace('47,840','47,920')
    h=exactly(h,'</head>',STAMP+'\n</head>')
    out.update({INDEX:h.encode(),an:search,bn:dbbytes})
    directory=exactly(src(MDIR).decode(),'등록 자료 47,840건','등록 자료 47,920건')
    m=re.search(r'총 (\d+)개 제조사·브랜드·공급사',directory)
    if not m:raise ValueError('missing maker count')
    directory=exactly(directory,m[0],f'총 {int(m[1])+len(NEW_MAKERS)}개 제조사·브랜드·공급사')
    added=[]
    for k,rs in sorted(groups.items()):
        name=rs[0]['company']; en=escape(name)
        listing=''.join(mkrow(r) for r in sorted(rs,key=lambda q:q['name']))
        if k in NEW_MAKERS:
            if ('/'+k) in directory:raise ValueError('new archive already listed '+k)
            added.append(f'<article class="row"><div><h2>{en} MSDS</h2><p class="meta">제품별 국문 MSDS 공개본</p><p class="catalog-count">등록 자료 {len(rs)}건</p></div><a class="action" href="/{k}">자료 목록 보기 →</a></article>')
            out[k]=(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{en} 국문 MSDS 자료실 | MSDS 모아</title><meta name="description" content="{en} 제품별 국문 MSDS 공개본"><link rel="canonical" href="{BASE+k}"><link rel="stylesheet" href="/site-clean.css"><link rel="stylesheet" href="/assets/moa-catalog-ui-d330eaf9d1a0.css"></head><body><header class="site-header"><div class="wrap"><a href="/">MSDS 모아</a> · <a href="/manufacturers.html">제조사별 자료실</a></div></header><main class="wrap"><section><h1>{en} MSDS 자료실</h1><p>등록 자료 {len(rs)}건 · 제품명과 개정 정보는 공급사 원문에서 확인하세요.</p></section>{listing}</main><footer><div class="wrap"><a href="/manufacturers.html">제조사별 자료실</a></div></footer></body></html>\n').encode()
        else:
            candidates=[m[0] for m in re.finditer(r'<article class="row">.*?</article>',directory,re.S) if re.search(r'href="/?'+re.escape(k)+r'"',m[0])]
            if len(candidates)!=1:raise ValueError('existing directory card mismatch '+k)
            card=candidates[0]
            cm=re.search(r'등록 자료 ([0-9,]+)건',card)
            if not cm:raise ValueError('missing archive total '+k)
            before=int(cm[1].replace(',','')); after=before+len(rs)
            directory=exactly(directory,card,exactly(card,cm[0],f'등록 자료 {after:,}건'))
            page=src(k).decode()
            page=exactly(page,f'등록 자료 {before:,}건',f'등록 자료 {after:,}건')
            page=exactly(page,f'연결된 상세주소 {before}개',f'연결된 상세주소 {after}개')
            if k=='manufacturer-cosmo.html':
                for u in UP:page=exactly(page,escape(u['previous_url']),escape(u['url']))
            if k=='manufacturer-kcc.html':
                page=exactly(page,'</main>','<section aria-label="추가 확인 자료"><h2>추가 확인 자료</h2>'+listing+'</section></main>')
            else:
                start=page.find('<article class="row catalog-item"')
                if start<0:raise ValueError('archive layout changed '+k)
                page=exactly(page,f'1–{before}번째 자료',f'1–{after}번째 자료')
                start=page.index('<article class="row catalog-item"')
                page=page[:start]+listing+page[start:]
            out[k]=page.encode()
    marker='<div class="catalog-hub" aria-label="제조사 목록">'
    if marker not in directory:
        match=re.search(r'<[^>]+class="catalog-hub" aria-label="제조사 목록">',directory)
        if not match:raise ValueError('maker directory insertion anchor missing')
        marker=match[0]
    out[MDIR]=exactly(directory,marker,marker+''.join(added)).encode()
    xml=src(SITEMAP).decode()
    locs={x.text for x in ET.fromstring(xml).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    paths={BASE+r['path'] for r in ROWS}|{BASE+k for k in NEW_MAKERS}
    if len(paths)!=len(ROWS)+len(NEW_MAKERS) or locs&paths or len(locs)+len(paths)>50000:raise ValueError('sitemap duplicate or limit')
    newer=exactly(xml,'</urlset>',''.join('<url><loc>'+k+'</loc></url>' for k in sorted(paths))+'</urlset>')
    if len(ET.fromstring(newer))!=len(locs)+len(paths):raise ValueError('sitemap count mismatch')
    out[SITEMAP]=newer.encode()
    return out

def main():
    a=argparse.ArgumentParser(description='Apply the prior verified backlog and the 80-record industrial audit in one transaction')
    a.add_argument('webroot',type=Path);a.add_argument('--prior',type=Path,required=True);a.add_argument('--apply',action='store_true')
    q=a.parse_args(); root=q.webroot.resolve(strict=True)
    if len(ROWS)!=80 or len(UP)!=3 or not (root/'products').is_dir() or not (root/'assets').is_dir():raise ValueError('bad package or webroot')
    blob=q.prior.read_bytes()
    if sha(blob)!=PREVIOUS_SHA:raise ValueError('prior package hash mismatch')
    from types import ModuleType
    p=ModuleType('trusted_prior_msds')
    exec(compile(blob,'<verified prior installer>','exec'),p.__dict__)
    def safe(k):
        x=root/k
        if not re.fullmatch(r'(?:products/[a-f0-9]{24}\.html|assets/[a-z0-9.-]+|[a-z0-9.-]+)',k) or x.resolve()!=x or not x.parent.is_dir() or (x.exists() and not x.is_file()):
            raise ValueError('unsafe or unexpected path '+k)
        return x
    cache={}
    def digest(k,c):
        if k not in c:
            f=safe(k);c[k]=sha(f.read_bytes()) if f.is_file() else None
        return c[k]
    def matches(expect,c=cache):return all(digest(k,c)==v for k,v in expect.items())
    def read(k,h):
        data=safe(k).read_bytes()
        if sha(data)!=h:raise ValueError('file guard mismatch '+k)
        return data
    def has_bytes(k):
        return safe(k).read_bytes()
    def applied():
        h=has_bytes(INDEX).decode()
        if STAMP not in h:return False
        if h.count('47,920')!=2:raise ValueError('installed count mismatch')
        for kind in ('home-search','detail-index'):
            name=asset(h,kind); body=has_bytes(name)
            if sha(body)[:12] not in name:raise ValueError('installed asset hash mismatch')
        return True
    def verify_latest():
        h=has_bytes(INDEX).decode()
        if not applied():raise ValueError('missing batch marker')
        s=has_bytes(asset(h,'home-search')).decode()
        m=has_bytes(asset(h,'detail-index')).decode()
        sitemap_text=has_bytes(SITEMAP).decode(); directory=has_bytes(MDIR).decode()
        loc={z.text for z in ET.fromstring(sitemap_text).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
        for r in ROWS:
            path=r['path']; rel='/'+path
            if p.js(rel) not in s or p.js(rel) not in m or BASE+path not in loc or escape(r['url']) not in has_bytes(path).decode():
                raise ValueError('installed row mismatch '+path)
            maker=r['maker']
            if rel not in has_bytes(maker.lstrip('/')).decode() or not re.search(r'href="/?'+re.escape(maker.lstrip('/'))+r'"',directory):
                raise ValueError('installed manufacturer link mismatch '+path)
        for u in UP:
            if u['previous_url'] in s or u['url'] not in s or escape(u['url']) not in has_bytes(u['path'].lstrip('/')).decode():
                raise ValueError('revision link verification failed '+u['path'])
    if applied():
        verify_latest();print('ALREADY APPLIED: 47,920 entries; 80 audit documents and 3 revisions verified.');return
    if any(not safe(k).is_file() for k in ENTRY_FILES):raise ValueError('missing prerequisite asset')
    prior,current,after,n,nup=prior_plan(p,read,matches)
    if not matches(ADDITIONAL_GUARDS):raise ValueError('audit baseline asset or archive differs; no files changed')
    def view(k):
        return prior[k] if k in prior else read(k,(after|ADDITIONAL_GUARDS)[k])
    patch=overlay(p,view)
    result=prior|patch
    current=current|ADDITIONAL_GUARDS
    # Keep all required current checks. Before cutover, confirm both paths and bytes.
    writes=[]
    for rel,data in result.items():
        x=safe(rel)
        if rel in current: old=read(rel,current[rel]);st=x.stat()
        else:
            if x.exists():raise ValueError('unexpected existing file '+rel)
            old=None;st=None
        writes.append((rel,x,old,data,st))
    if not q.apply:
        print(f'DRY RUN: {len(writes)} files verified; {n+80} new records and {nup+3} link revisions; target 47,920; no changes.')
        return
    # Serialize cooperating deployments using the webroot directory inode, without leaving a public lock file.
    dirfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY)
    indexfd=None
    try:
        fcntl.flock(dirfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        indexfd=os.open(root/INDEX,os.O_RDONLY|os.O_NOFOLLOW)
        fcntl.flock(indexfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        backup=Path(tempfile.mkdtemp(prefix='msdsmoa-1227-',dir=os.environ.get('MSDSMOA_BACKUP_DIR','/var/tmp')))
        pending=[];done=[]
        def prep(p,b,st):
            fd,tmp=tempfile.mkstemp(prefix='.msds-stage-',dir=p.parent)
            try:
                with os.fdopen(fd,'wb') as f:
                    f.write(b);f.flush()
                    owner=st or p.parent.stat();cur=os.fstat(f.fileno())
                    if (cur.st_uid,cur.st_gid)!=(owner.st_uid,owner.st_gid):os.fchown(f.fileno(),owner.st_uid,owner.st_gid)
                    os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode) if st else 0o644)
                    os.fsync(f.fileno())
                return Path(tmp)
            except BaseException:
                Path(tmp).unlink(missing_ok=True);raise
        try:
            for rel,x,old,new,st in writes:
                if old is not None:
                    dest=backup/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(old)
                pending.append((rel,x,prep(x,new,st),old,st))
            if not matches(current,{}) or any((x.read_bytes() if x.is_file() else None)!=old for _,x,_,old,_ in pending):
                raise ValueError('webroot changed before cutover')
            print('Backup:',backup,flush=True)
            for rel,x,tmp,old,st in sorted(pending,key=lambda z:(2 if z[0]==INDEX else 1 if not z[0].startswith(('assets/','products/')) else 0)):
                os.replace(tmp,x);done.append((x,old,st))
            if not matches((after|dig(patch)),{}):raise ValueError('post-write content mismatch')
            verify_latest()
        except BaseException:
            for x,old,st in reversed(done):
                if old is None:x.unlink(missing_ok=True)
                else:os.replace(prep(x,old,st),x)
            raise
        finally:
            for _,_,tmp,_,_ in pending:tmp.unlink(missing_ok=True)
    finally:
        if indexfd is not None:os.close(indexfd)
        os.close(dirfd)
    print(f'APPLIED: {n+80} new records; {nup+3} link revisions; 47,920 catalog entries.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,AttributeError,IndexError,TypeError,ET.ParseError,KeyboardInterrupt) as e:
        sys.exit('STOP: '+str(e))
