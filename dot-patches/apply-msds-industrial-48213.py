#!/usr/bin/env python3
"""Guarded offline publication of verified Korean MSDS catalogue records."""
import argparse, base64, fcntl, gzip, hashlib, json, os, re, stat, sys, tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from types import ModuleType
from xml.etree import ElementTree as ET

DATA='ABzY8000000t4-RZEsx1mF8b*2v}nlNK<v{y$lEg(V7@R>>VRA-~k2;qh4)}C6Y^0k&PgL;>d<yG!uJbjg_qARWP179w>lf%M&ePf0>^$`%P^Ahked%QtGCfEw&uD$e^7-?3a7H?mcy$bDpPe)v2GH*jT%`dE)86|H+Bfc)p%^`h*suf3|L{)Xm=63+r{G_tHv!t+)N==i67W_Xanw-}}Su-uB%q+c)1C+_<y-%j+k;ccQ)?^VZm@_%N@XUyrMA;N$0??LG5qJ-?FUIsRhv!utBTmAZj%&R$r3<sVjhFK)!LvieHznZI57UhlcBf`iV-)e8;3dSRnGaP%kmh^4N9QujAn*78chhg~!2{L1F$%G&DieTiFj_zIt1s4wrnmx4lHsJ`_0=Erqo_k`^)-Wh!S`yT%6T)W$IOGNlOo?D5Vm96zZzjtDNV`Xh)W$TTXU)fl@u#Qs(H!lx9`C$7$F75pDJG=J6Ip^Z)D;MG`+|+Ap-Bn*$-P&NY{P0J3dtu`oUcS1uwZ8fE$&=?_$$NLX1pA#VYZq6~t;Mo=^86<L5$?Z9@x!%^8dvvT;P2TpXHVkWJ`90(udQ|eY%HyphTq2}zOu49r3pTB3%`B;*q1lf&eiUAt`B~5`#=A9@5`_5-F<iP=B*yTx(y%r-ydw>x{Kpi*S6RgyGP=Pd$%w3cCKE(_to!vgZHlwKKZx7uRkAL|9bm3*LTmwmpy!o(|fq;!6$ERzyHqm`=2i1!&^I7KG;2K`^&o{U+rDT;GJvu6s-(C{-C#W4YnR$(cO3X_#2mdJHNU*xN&#q>b1e;yMteU#4Zvy@~bO9jxh1o#)XPLi(9Yag4Z|J%7whOdD40<R2I^ZiPifmtxUnCu=MKI`ExiQHhg*W)hLZ+M+?$LU6N}-n5tVK9W$wFlgZimWU8-1IcJp;QZ(17l`OoFwpA5X9dZ5pHttM$-)7w%?peGy`1tnrjc*2DT<hTQT8D#^qqyjwf2IGRGj}h!tZc5Ii*LNVxprYAa~t@z!TUG%I&b^SJNNEfg2hh!^m`+am#2H%zx#Ud*`-~C<KNz24dH+0!sZtKkkbEs4C?aqTtVJ7_qg!ZeR5OaO>#+!8Sy=8tvSP7#(rENeMY3KlB+Eyh(OW#TxD^!QJsi%GS=AILe@nUS4=8iC83NBCd#I@^<=V2Dfp0GNR-KttJby_i)kVqWuz-0{pauAyZy5fh(EJ-t~?BIHD7?M?-1a6$;}Aw&O~#@wOZhMW?Y9PQxQox8Ob`MorqbK;3nc)l9Vk5p_(y8iU62Pt(+CnD$1?Ol$;Gk%L>4YC~{IYgq*dK)&)A!xHjT+kIi=D&dx`dciz8^PQHRJ?ET;ey}yFJ2mf*hojCZ--EoZLths`G*xuu!JoKfRf^xN_XG1yL>x*B_8RbSSU_N{LZnlA>D{sNlbrmf;pxsSQ-_}VZvoFy}6-9MU=~5IB?~wI_F432weNZxq*rIkad6N-GLMXCEAC550NsH6{7kWD%UD^IWzaPB!X>a?tx3+KH+5Q4n{iiW0K0I=s;J)AD<G@?WPK3)T@IKv_OF|rdgu@Q8zrH~DYzVK}+Tv1F_+wQlt&tN{=>USBQ%YXu>V&8@NF4&zmX$NP<*1|6DpXsM@T)E${LtgJrW$MwA{Tv>5pK}h*E_%Zh^;LLU)&r6wV5lR&EtZZIz}F*f>|xu8NtlvyLq)YxcUv=%^B0Ce{O;384+z1;97GwLMQ7h(AkVFYBDu%+Gwepi^*$60Io}vL`nt(y+Dj3`)do0U41rWlPO^D5sEy=l(mUR8PVYx`0VAKpWWL2?VaA>Pruvw#jWknFZBlBe6(}rEwJ;ezZv}eXJfn^r}Up&`Ck`S%3Se2+UjF*bl(@$mwNh0x|vame|d*b99nD6s1JDo`&nVHB;!+BBT{rK85fK&Ax)<0%GXkBO4<14oFiXD49zL;iV#8BL=fnnK-H}jN{}uVB0VST$ORX|@rC_VUCu~6T{qS?*Urs506b{+aU%d|yqz}K4w+8JDg-Rl`ivo<nbKrw$o1K|R&q(9k~Dr|2=KWS<D<-3@M*!O(yBL2Hw`fmf-hb+f=bs$lpKZAO*G?*il72Xxg#9{&WwhDo9}SjqrQwz7>E6t`NI9ow;FPvs@BcSL+(!!<YkfPX9anrntbxsHLa4bUV*wBm(oO#L&_^HWNI15R}FGdh0ztc9il&nDx*wQ<)*yPB1C?~o)r;~)R`(|Il>^9(!<U_8~hxtUcbpM{l%RJUVI<hvYTKsH*61^do;Eo)-|VW;r63^4BInu_F<@dB3Q<aA7d=<Vsrb=&xdBbjz5DN*LrN)f4wsJ)urC{l}l*k0HikD%_JqR6bLzBmvt2)2ct5D>dQo^0@PL%n`IQj0*b+Ta+G2cUXTgeOG=tlE1~49w6euS!W(dWTS(a_1l9Y-?~Q|YXt^=OD$Q9L_S<>;(@}^jJx_#otsNGirZ2)&fZ8#D@~`(#=eo7F%F~Yc9X+@ELhrqh;<*zOk^JWE!N+gGWp_u<d+fb8=RB7U*SA3NIEpEm*Z?&zs<I|nD<QRA6O&nW<gZfB(g}f7tDR3#f`*5rLvG;K)o81oma(wDR^)_L+U1&R0>Az?D9&-SdkWXLaJ%`T+VprN4as-s#;w8S8~eDmGEZPcZM4zDLS6Tjm<n~hAL=8G@Ec>Ee{T0B?Y+=@FBtTDuMWb0m$m=%k30W#jXB|acgGAm&lq49F<?LG*2zO%8zB^MT%0dDm*6IksoUnP&PexKB%x|(p^9n>XY?kNB&v}_ErzO&CZ+-wF0`snhOE67_2_4EZ^eII`X&Cj-q}^FPQH+o>uuk<vzxfKuU?1!N235v==0(83<4u<K9<&Yec^{O;UKN;mq;J|>FIlRSP1PI2h^Q`8b*!|D%<2r$jI!H+C<DFFbE@(sVcYxg5WL5Mji^gK!3Y}k7IT=C*hz1QYGJ#bFtb6nO%iF!a_R;@j~zH>1S|*9mZK;zWvemKYrBfGS!{Id!Hg%jiQ~;m?zSA+dEXIw@m6uPS5oF=erD>=u7h~C-L3a;@J~N67RUY^+oy~9~f5z2wUTF7R^ahtBTQjGkLuU0Boh9ERdNg>Oz!T^w8WmQA;IiuF@!-o2bbdYB0C~%5(HBBoU5$`u3o^FZG6gx@Tfmoma1bf)1|T>cPyz`K%+L?oOH`sQ21?++lLpmul+s@Nnd3w6O^;F0%G)S=&_|f^d=)sVvDSq--t2<fUb*Nx&O|UTK^XN(fQrT5L5S_~7b^Ou`S5;1RZ#D9Dm6K5nD~=z%!8SsT7XJx<PVUjdHMT{~AVk09KMlS)jQ0>kIc7v*%=%x&&37d<$0yN5D2x9~uxcki?tD)k3%o;khuHt3P>x;Oj2`#Zb$mY&^vH5B)|FU@l&j%YBUg{<EfEE3OPg_3u+*&vduB}MPUWQq^QXNsU&sw>j@>KjOcPENTPyXkW1doPRiF*QTJh>#?hfi-whtWw8;7r?7Y>_&%!qsIaKpgVca!DF|{$DcDp(`L=dC375DLT82k)`BX`Mio-2(Cop-Kne<-oR-q1lqWx)6E5)VHzfkeRJF?*?4c;*ovgtKZLEh%h%Qv{4p}{-id5c+qNPwa9&M@s7>M2vUO2r6{X;-q&mZbqe5We^=%QPTMdBW3`6)oeM`g1R#ij=0u6UGgGRrTniV{+VXphRcnx$xv2D;>!98S*OAQq_PwF|PEjIVO@QTk@RarSs5?iY6zJ$KIky>=);kCWz&;TIo2StG>>`b$XGi$p!^yjEYyc*ywJC}l`<VOz^?@)|XhM2wYq263vCi)k)Hz9U?C83g{dBC+a^!3kchR&;2DH0`~y)|q<56ZK1v&(2?(H`rf#{B>*q`_#%%Gf#7UQea;U;LQkjkqV`zELA0xKqAgi*7g8aE(!(HLdysVp=6l?Xm^4-&lF;bB_UwA(7e!6Yi~i<wUbWilq`j2j__kQucUkS`_lB6(Qlt_|Mu44n`^!8+n*0UzSFyR8yEH;pASCk48A-*<L1GM^Mw0oqmMac56F|5n%~uo58FFy%@^{p!z&GTSdSZ9{j|XTjMxt`XQQeK)pNx+l}W^$CRdg5$!F^dNfUII(R&i$1X=o`Y_ZnsO3HhI#E%%Eim}@8I`>$zAW}!UTGS9tNFJvjh5gf$u+JyX9s9eDKK|pnsWWY8NgfmI!wwzx7mL?sUDpyqw$e-J?y7v1*+dh4oIK5zC)0*jTja8G3EBXfo`Q2S$Jj)1u`uvOkpUv#2O(q1F4P#c$_5JI7-0YL@;;yVB(T58`y<$2<oy}3Z$yx>XhSJh9e{nEEXe%ig{!=TMtTDkUy<4=3#o9t2@0w~r;6;ayl^VvrOB}vSF2XCkZ{_0^7=?)KcKk}c7E}DE+M!5@3*&qd7YL1&b6x#fj!I@=3%B~ZIY%Az0U~fdv_5CuI?IQ-nb6OIF)}lgYUt`n!FYzL+RwArIAU7JXxW~kbzc<q#lCQO{+#0unbP{LiHGAc1qxPf>%_eaZ(mzgsl;hUphlafAAeH^5QekGgtrg!@=AC*t_?|H(eR2kMF>Vw|{YYaQP1~{fC3wyqaqQV;`P9XEg7%dDy3Ec356!>dYIOb+IbjWbSa@%IA+eL;sE@$@=JQY)GY&ED0GD*mn-{fTHZdSY;}gXC)OHX>W4|#}-Dls-0Cf`3f0cxe!IvHj)k=N<3R46Wy_a_446hy*wG#%TEB-%YRN-+hYgow1D*(ti2?k12u0GC~#=P*JhoaJf<de)I~*=s-hs2@nG4a=Hi+OCFQJZ^ORfARy3z#u=pQ^6q1s>2g5PR*55zN*?J7f_euBkOwDJ`8`8UN9v0HBPxeuecKhbYjx@9P`UPNV<gMJD7Q6e_i02P8&GiX|g0{KH@RLG;ks#b&WD!l%GDn%3RGRF>P*8Z{yi4Hs6jSzD2B}OkxdG>1v?v?0KaZy2CsTmgN!yf~Zi<q1J{_A-u>9yyusk^wEI)xzFhh1HE(bg7bor5H{*pq$f)(s5>`twetW-m)Pga`}MJqx~E=^-v^T|6TdI{ODQ^_SXXme{?h(eGzF-J#U$fUV)q_J6P140lYRQ(ex5<5#MP;`bl!42M8XeLt7ojBJxu-D?@34!pBA_U?XaC}8&k=7?+8JS!==ea<0io6S&_fi0@2Rt<oGKZXqZ19i)!73LuDau^qB1kGw=Sb=~E8jT5gYVmteB$`fl07C^UOohtmnUI)dG1(Vo(;=kwv2wnvAoF3`|`3Qn_5eh6xg&ktvK-SJXx)$=1r+OrWUJI&AC>q0j3KNx3}c7b3zs>A}YpjP)P6&n3gWeNZ~jP!f6_*EAwFcl>;hI@bPoS@8MUkb}Le(otci0tzPAKBzEcd?(5<DRDO3jCjJCUQgm0hSbMs!IAm!uHx)uI$w~{9Tglbf4;YuzF3T(v2`KLDs?RogVH-7_i=`mFRWTRA@xzM%G7xpE(TbdtO6@ox{ri81ti5yNL$2t`NWb|m`f2;_M<coWp^V*~G+)H;ws?3APU<h=!I^HaFEaMTHRLUOF6xx3tBN$(we$t)cQX5KP1dYE&skHA=eY!dKa!C0gUyXMMkC3y)@zlf*``zW%4;b?wL$1(fMe6+jTJt-{2*J8A=b<lt!B0bqh=~n{gO~ezTBH%RBwC;qB>~fjcSIcn)vLRC2hSqVEveDrlpjSR=o;UDCK$XxRA0U^ETq05`4;)cUy@ymny2xIM@Kh+1BHbYHk0816cKVcC~Ze$Z)T{$DKk>(<?ryS(k@C5%Ai@4u-Q%9?i&=Mi(7awY6GVYAODp+N_Y%D)Qzg%4U;=$jHVnrvOE)s3lVxFA*!*AxDQSk(Fx-$iLvwn#;Q#;mM<#PXDL}gAcxbXLR7}z}?Qe6Xsu>d0(@K&CaSXAF)-!%-MOrk>(3^2)>O)rrtl4-Aojwm>PKbXL8;ot6QE-rYkvDYa+<rmZfgRNM}Wj+62#pIk;2}ShI_wxNMz@HbhZN&bnz^k3m5uO)o8XR{<YA0NLY!erb8WNPcPgTNGc~9n3y>i8smP1?Y=uv7OP(JB*hQYmtRF4K70EAh_CMn7nOa)zO+HD==-0t1&rUg(fe+*YTAA2{1x?sk0|52zk8aB$X4*RbCNxl(V;d0QG&3t{%p@oHNelcZqYg<c}51<pSo9QB1v6YUF}6(F-oOrd4g;>&Y7^*aS>xAG4`hBvlE3E?mG_2L};Piszq2*{UPR`Qn_#8wwFhfV@7^BwhW@kM<^-44FAPWc#<bCO)d(KiOn>@?4R>*W%#^(FFb3C!0J`xGQx3V%o{XeUUO)wu^?Mu&E@aY$VYRSTCZAYcY6lqEQ5uokUJfNJ%PsswFwl_}q$>s->uMMU22#Nohy{XOF?OlMX7&heY=BBxEno9oe%?Jqdjw|LjXejs~(9kF@qBYvn~HTP!tIRb~keYOW_gnzmAx(tH5>_KFvS3Mw|+1`V$S5H5TaN!!3vQ+#Pjm}p&!k;|y&>isc5wm$u%k^O}K=IogVqiP52B;K9#1hx|2-|k~oUz6Qfx}92*K_8b*hGCJov8cu}b8Tc9k)<my?Jz|+N6|-9<>ZPC{J>gzaBmldF9PRjEp1ROm;}1+k=~WFt%+2!NnD0eYgbeBA!rMle{}i!nZJGMsot}3^R>Fwd!AeBEuV||wGpHre8dCHqqhdXzJ2d5@9#N|`N6+_jZ4`1^%eG_eTVHs{R5B>TkChN_4iuaL;C5{!UqA>z4xEokNt^9jBT?ZhgH${#|6O~qS1H>)<=)fZQs7Medk@SM+*=P-ura$^)GwdpMS*D_x|+htfAoI#fwXTe_h?G8)#{>4w0JH;zl{yUT!PraKQ)<OY5($|Mi8Ha*DK?g!Re4vz|}p?xWp5LUq5B<JKv9Y8}^zKbu?i^{rFiCMFD1^ZTFnc0Rn$ry)tdaOV3QA>aVp|8|#G8p98`{14Ak#&=yt?{fS0zrV#G-~Q~A!5=RV-ur4d6dWq4Cua-=*^1U++zo6!LXRIXv(y*pXj6Eaic1E{JqP7mF3P9kY>pvi1q6!<REI>(fhZ{Qsp1EmZU+JrM(>YU{o7~f4u8+Dot60K+#9_!&-clT-m^#on{_`-4?gTW!|Jf1DflFM6h6Bn9-vS$3LoAEWjNHPhwHg#s<d){+u?hEyvy~b-kSp|Ral^Mm}j$3q?!uOM4?Rrc6iP8<UH$YG&#!@oz6UUj3BwS;KB;Q82*2&Ld(pXlOb_OQ}CZtAp*84OI7ELO6Gp=-`#oZ%CH=9?}umm%P&&5Ytk4jryTd4;c}#n1CePTiA+18@{yd7IaN0Zu4c@fY~&#__gQETSyM0YIjl%pz)wvMP_Sg9i##WcfT@Z2Y+f5*LJLh8;i{D)YMvJAp>`#23S?DvPFh{03L*-4rl>kbQYpA*%KY&8!s)Yp=Y<%lF*x|s?{<E1Yy0!P;j8fxs=X7&Fgf`8gPr&8vij|E#t0_=-#ch^{M&s{-1qG+EJvC-)VNe9RcTT()ZI7Z$uP`Ow07WH;_lphb!{C$S$b`wQ?6a_{q<(uz;$tNoZ@5JMqE`-u@O#PTw8ks4ZW86W+FY+p|d+s@=kPtEbkwGkcef7UVLM(&GW;{*u9vp;fZaWTg$JV`X5iNUN}#u0z{c}{92ysq8z_Wb>oyaW(a5b)Ycp8_0*3af-?))H}CWY*Kh8;{naR%@B1a=`pZ#VANG_{**iq|;FAv#9eE6~H~8xM;QgDUn)mMDvrCU7do`s@Mc2|u86R6L$fK<uu+KLnZ}tQ>ts0oHX*OFYeXyY!Z>0w#vmyfj#+6W%j?H=x^fy^x<IZa*!=0t;*2dbD!K;VNHMHwb;nVELfB#_c3Sp~v_QE=J>EQBpM)!S|*ZaW_Mn|k{m(AujP&I7s@D&B=5p|08t((Hn_jR{HAHPz=B~$!zuX+K$_9L(9h5N7WpJooT!|xL)Hi~Ooj98DSX&;NNz@QNnvyohO%w#orhIh7FQKU+#6&z`+Zq6b@7i~j{iloiO3$8HA8+zMho0rn22BKa=t>0>gkhOE=<%h}Hw|0mAh##PZ2We1sJ877a&tK-?&6kXzdFP!jj9&i3;KtYA?QlA9v|2B|+_lglbV|U(u|U#B!Erx1v9em~>%-5VK4H*1<cf#DK{xY;E<QEYs5LS%L|b&r(t8LaE(vdZP7p}RS_%}PmBPLdwYm4ZB6(jEv{-A!Q{+wCtZ-b9);I9DDjI$~S15U5EblF0Lo`06CVfo46SJEuTlIWgUwXa!LGmtHBI)6UQA&}?Le$wJv~5)fUR<AC3YDPOY~unuIq8gp$+{#|Hz8(ov%<4qT{~a<o0SpJ_l<<eh99DerGMD$))PJWL`vL4Nje#@P@A1AjrYOvjwpKG|AvffQ7M_MPrk~KWqHs}satX7T)#7S-)UVzb%jBG8#Xlh2~wL%5;@J<2<a+}3npt|ujyEF%`G-a9vHC%UM)d{j@oDWiH!E?6IG-NCLD5zF-zwh@9Wi4iOtlaL{`O_VzO6Ga=lO^oh-^4WNIj9Q1tz+JnXtppHL!bkn;xo=VVmjQEQmo`iL)DQ;}rB&zg{}p-@Yffm#ez)?!)8aWpwx*nz)l=@Cv`fS(lOoy!S)AO-E=n?Cb+8f1B}O?l@ND1t}F)ym`URZ3Mr*-zvP8ym0`N$G$Ge9%@_ITHS4WDcFzLS-QhP*CB?(n<)56!tDdYRD16!wb=%YkUJ`v4Kk><BE$_K9pu0G1pO$eo=cHfFNHq@$)=4ddpU!i!IE<mDiom71m;7?zN>A&zQHkhEfD&(n%WFF2m(<oDQ<Zh!^mhpi+%I8CUB@7NJ?hV8_fGl1v3r*vSZ780`cEQweSqwy<|qx@IM`Pr6x3#whfN!UupnZntUNxQrPn3q?5PO(?v{v(01o)hq;>Q63zvY9Ky4H0kc&SK{s>lYAkA3vT#L(VTaxD3yS;l9dj?R)ZS|C^{=tRl*SrTTIDfw5^)0ExZ>6{#XU$H*y00xYrgi4L69C@E=#PS4JvC4D^Qsj&s3HIUrkA-q5}!+<e2IQVb8-!X9I78HKb5`x}8s=y5Du)E2eZ76O^B3jYR|DY;xkDC~<>IRsds5FVvmiB3lYT+}SB;r%Ubi2$fdqire4i=uFVND*IgTtGLc`!+=E^KgX3K7besS85FyRxZLrvlCpe8=ywh2&%YJl{CCWr4-O@!MD-2AeX_T8}0;=u9aLknj+-iZz~!0ZUf{+8?%k6TEurx@S|9zL-N<kcC`#i=3-oI8vNZ-MI^vwj<yA^kPtGh!zqZIut&trrL@;pP6dpjNw^%WS!56mK?ELH3n!Am$)F$<##pTu)y9TYkYs2j!R%?w=PT|P*Ntm|6N(&+%3Scg?6nm=u){s3qXo<i0#?JXBVq&~rI`S$XIR~dmRt<Z#ezr%BPhZ_c?`?I3a>W>*{O)4=n#n>bWJ?)4GJcDYYO~BHCq)>BS}QwTt)jVxMFj2v9<y{<bcp2G-8<45mAE1e4eYzpwEmD=v8*HqI0>wN{2%wFS9W`m%zd4Lb3))kt{AhnT9A45~5oXz&wJnB_q5<rfa|&x}~e?{=g3%!c!(C1MdlmM3r$<lG^<k7137~F+NrFV=Xv1zyg_1L8gaUL_+9k*5Q(IH4bi)oQfuwnBg~LeyAw(%tRm&@c>Ax3J&MZUR$L^j-puuLDkw;R6`Ikh>UO}ghZpjJuBh~YzFBFJ8H>nG&!U@YsP$I`rh_PZO*U~^^}1b_GdV9t-y6b&X+vr646Z{uZiJRcp-%VaX?FedK-%y)3?UvXTBiI4w@Gn*%;t~5};K*QXK+lLp<X>uo069{vfL-Buc~=u1#Rke{rm>sT=Vk&gWvI$R2q2NTDtW3a$ui!ATHFkkCSu;8IFz2?nRY3<Q@j0vue$r(-spx^w8$CqSt96M|Uh$6Go?q-Jy#X)@?GzU5Yl2=opa1-TQ~+pLD<2g2ZxW4<wU-$JyNVGIO#5E5B{aemx}D~C5)F1l1qBwQ#uhJYJD7<7l2=19QLDK!=kr*E6ao1h|{z)@|0msUgkLx}Lk7o?hyc>xWG6g!22&y>PF<`lfga{*a7X2a>*G$9^FkBh+9$nChJnngg~L=*w{a6&b&Gb6YuxQqvt1GM0-0ig;31hjN4ZcN=429yzfE)6moR2yQDkx_HeoKzKPhZ4x)NhJhc6|0u$H6R;$4))~qjNm)k*7R*CU_%S4jZl}othgi_4A=)((t$&89^xn<Q>_{njt=>!dGL~K2}u<e31i%5Y7u?h7XYa=4l=mz%wht3tAQl|ODXEmT}qK!gr+&8IIvHG&me-3c1?}@;k3%$AomT)98QHhfa8JDR7tFN;N9>NM1A;7MZU%50S$^5Y~Ux2Lv!5Pm>*6rH_UA%WJ^*AQz1I=mI7VPrGym^yD{@2=|E$l?6SaZM+8=jZUkck1nig%r`Iz@+>ks24GbTq;mIpp5fZEv{Mrd5HAsHW0Hu2*o_Nk$D_jl@2RktRFoxyn1rw3KRFDWv0$~D3uTdC{^r5==sSpkWF+Ig^cn^vpRA>qziz;HKMXVgl%hL<Gv95=!aWoL1`4$d@@SHt|RtP`znoM}vkWXVpYC-&ftLhvxkgv&QJ9b}F3r=xcRYUSYU=y?@mw9gySw|;9oLX@vXbwUo2m&vGPhc)KGTDv>)NdcRnOgD&aRaFnR1WDj0y@wGhzQX@OBkl5#%2zbK|>%R-yp~0{*e0tK*yD7X{@d3WjW9m`UnD8Ah$u4mmnb*z!DNi{ERn_%VuT#a_#O{IL+%4BM_GnHSAcfoL*l5ScY?F1VhN!SUG=#V{^cyfQXOAKyf&@D}wg$@IenA3RQ$CFY!+t^ZDtkouN~d26s2$#16qQLxARnJB2vOF~kCs3sD`M7rqNpWh+xP<XWn{UmlI|-s!6`8DB6C7z{FM<Rc~51qUoL<P$*eSmna+B;*fLc0@WNgC1vk3W8c_%nzro0|RGs9B(S;5rlcDVMK5QMBeqsfV?A$coo34!7X8E_$5Lb7y?8i$Kfz$!|97rU_-<u%J3EoU520nw?s<_A3#T9l8DfYyAH@&@R<lMiF}&~aMYaZ{W!;-HcKA-(BKLr0=7aVLX-*`&KJNv@I#V|E93A;xTO#fe<^d+0ntE~gd~PM8oRHl^LC*tC43y048K-M8Lu@*bqQG<OF@wL**oZY(0PvBHsBDXFWexK4UdzK;cMyyLEx*gjB!wP2t6dBA^?4l^eCY5pusC4*RsZyH9-Gr3x~ixA=_%df6QU})FtQ?csF_smUlYqZixZxWecJiNC%WFbhO|im%xhP64lI71vrDryj9d#Je)ou1O25D&5<ghe0Zpe`Do^{AaD>K)dA;$M`mz0g8SG2VUZ2Uumi(~cGhFOclyI+XgyFPL;}ehUS)@FaT!M-z2MRykKr8>JkY{!POFS02^}qL2!^d{#<j!rCtJv0UOFDQfn}gZ&;ToA#iQaBp%xqqJ)de$+JospHyJd?s@f=le$TTEiy>V@<w3kdXBiK&V3Dw*H5T;MdVV_Q$Y|d>*%rX{(T4_7g>x6Oc~=2*bXXWL1ktEk@K`X?5Bf|+bUs-D{sNVX-V!Y|pazBk;F(G>tI3G!wV27HtrA3t*>Q_T4hKO;Ke5bO4YC|A6WvTuiV{W>g%_WLt@9jrK^n+{2ye1MzsdtfTLotYkU6+f95yuiN#Rv)h`pSbJS+hWX!t~h&jo~C2g!vz)&Q{FO|ylL+&|8}Z+soW6fmraY=M852owP(hr~_DH^pb<;ebAr6cE`I2#A!#atfiF)s;NtXl?^@0OJCC3E*26N(o)a!%;3NTsm$Bu>mnOp^sQY%Fw7|FxrElC3%?9+?2TxHG+^;n$-kHTLZQNnFqBDRqZ-4;8}921n{GaK(7o~8XUZ%coUxp@bqNJFzBRWd8P(PIP5CmE)qcmQVQt@<laTlGK3zN(L2b=1+)t+FVu&g2=K1dhHK-4KEs-zgC6JyWk8CgCL;0xSViV|LJipy61{RPQ9R<{Nu2oUPyatTESN|%$N&H'
LAYER_SHA='162f1da0f7eb481c4a0cb1a764f258a9e86c0071557ccbeb5fa81aa2a1a74a1b'
PRIOR_SHA='8d9da930bff4c5ec517a53010943da5fd653062a0a8da6ebdd9d521f14fd58ef'
BASE='https://msdsmoa.com/'
INDEX='index.html'; DIRECTORY='manufacturers.html'; SITEMAP='sitemap.xml'
STAMP='<!-- moa-industrial-20261215-v3 -->'
OLD='48,169'; NEW='48,213'
P=json.loads(gzip.decompress(base64.b85decode(DATA)))
ROWS=P['rows']; UP=P['up']; NEW_MAKERS=P['new_makers']; GUARDS=P['guards']; CURRENT=P['current1227']; FINAL=P['final']
def sha(b): return hashlib.sha256(b).hexdigest()
def dig(d): return {k:sha(v) for k,v in d.items()}
def readmod(path,expected,name):
    b=path.read_bytes()
    if sha(b)!=expected:raise ValueError('checksum mismatch: '+name)
    m=ModuleType(name)
    exec(compile(b,'<checked '+name+'>','exec'),m.__dict__)
    return m
def locs(b):
    doc=ET.fromstring(b)
    locations={x.text for x in doc.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    if len(doc)!=len(locations):raise ValueError('duplicate or unexpected sitemap entries')
    return locations
def archive(k,rows,listing):
    name=escape(rows[0]['company']); count=len(rows)
    return (f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name} 국문 MSDS 자료실 | MSDS 모아</title><meta name="description" content="{name} 국문 MSDS 확인 자료"><link rel="canonical" href="{BASE+k}"><link rel="stylesheet" href="/site-clean.css"><link rel="stylesheet" href="/assets/moa-catalog-ui-d330eaf9d1a0.css"></head><body><header class="site-header"><div class="wrap"><a href="/">MSDS 모아</a> · <a href="/manufacturers.html">제조사별 자료실</a></div></header><main class="wrap"><section><h1>{name} MSDS 자료실</h1><p>등록 자료 {count}건 · 납품 제품과 원문 개정 정보를 확인하세요.</p></section>{listing}</main><footer><div class="wrap"><a href="/manufacturers.html">제조사별 자료실</a></div></footer></body></html>\n').encode()

def revised_search(p,l,src,r):
    old=r['old_url']; start=src.find(old)
    if start<0 or src.count(old)!=1:raise ValueError('old indexed link missing or duplicated: '+r['name'])
    hit=[]
    for m in re.finditer(r'\{(?:[^{}"\\]|"(?:[^"\\]|\\.)*")*\}',src[max(0,start-7500):start+7500]):
        if old not in m[0]:continue
        try: previous=json.loads(m[0])
        except json.JSONDecodeError:continue
        if (previous.get('name'),previous.get('company'),previous.get('url'))==(r['name'],r['company'],old):hit.append((m[0],previous))
    if len(hit)!=1:raise ValueError('unexpected indexed record: '+r['name'])
    raw,previous=hit[0]
    return l.exactly(src,raw,p.js(l.normalize_js_entry(p,r,previous)))

def new_overlay(p,l,read):
    h=read(INDEX).decode(); anchor=l.JS_ANCHOR
    a=l.asset(h,'home-search');b=l.asset(h,'detail-index')
    search=read(a).decode(); detail=read(b).decode()
    prefix='window.msdsDetailIndex='
    if not detail.startswith(prefix) or not detail.rstrip().endswith(';'):raise ValueError('unexpected detail index')
    db=json.loads(detail[len(prefix):].rstrip()[:-1]); seen=set(db.values())
    groups=defaultdict(list); edits=defaultdict(list); out={}
    for r in ROWS:groups[r['maker'].lstrip('/')].append(r)
    for r in UP:edits[r['maker'].lstrip('/')].append(r)
    for r in ROWS:
        path=r['path']; val='/'+path; pair=p.js([r['company'],r['name']])
        if pair in db or val in seen:raise ValueError('duplicate candidate: '+r['company']+' '+r['name'])
        db[pair]=val;db[p.js([r['company'],r['name'],r['url']])]=val;seen.add(val)
        out[path]=l.doc_html(p,r,groups[r['maker'].lstrip('/')])
    for r in UP:
        name=r['name']; path=r['path']; val='/'+path
        search=revised_search(p,l,search,r)
        key=json.dumps([r['company'],name,r['old_url']],ensure_ascii=False,separators=(',',':'))
        if db.pop(key,None)!=val:raise ValueError('old detail target mismatch: '+name)
        db[p.js([r['company'],name,r['url']])]=val
        page=read(path).decode()
        if escape(r['old_url']) not in page or escape(r['url']) in page:raise ValueError('old detail link mismatch: '+name)
        # Re-render this already catalogued product in the common official-document template.
        out[path]=l.doc_html(p,r,groups[r['maker'].lstrip('/')])
    sb=l.exactly(search,anchor,'// Industrial SDS audit: additional verified records\nproducts.push(...'+p.js([l.normalize_js_entry(p,r) for r in ROWS])+');\n'+anchor)
    sb=l.exactly(sb,'등록 자료 '+OLD+'건','등록 자료 '+NEW+'건').encode()
    dbb=(prefix+json.dumps(db,ensure_ascii=False,separators=(',',':'))+';\n').encode()
    an='assets/home-search-'+sha(sb)[:12]+'.js'; bn='assets/detail-index-'+sha(dbb)[:12]+'.js'
    if h.count(OLD)!=2:raise ValueError('wrong prior homepage total')
    h=l.exactly(l.exactly(h,'/'+a,'/'+an),'/'+b,'/'+bn).replace(OLD,NEW)
    h=l.exactly(h,'</head>',STAMP+'\n</head>')
    out.update({INDEX:h.encode(),an:sb,bn:dbb})
    directory=l.exactly(read(DIRECTORY).decode(),'등록 자료 '+OLD+'건','등록 자료 '+NEW+'건')
    count=re.search(r'총 (\d+)개 제조사·브랜드·공급사',directory)
    if not count:raise ValueError('missing manufacturer count')
    directory=l.exactly(directory,count[0],f'총 {int(count[1])+len(NEW_MAKERS)}개 제조사·브랜드·공급사')
    cards=[]
    for k,rs in sorted(groups.items()):
        listing=''.join(l.mkrow(r) for r in rs); name=escape(rs[0]['company'])
        if k in NEW_MAKERS:
            if re.search(r'href="/?'+re.escape(k)+r'"',directory):raise ValueError('archive already linked: '+k)
            cards.append(f'<article class="row"><div><h2>{name} MSDS</h2><p class="meta">제품별 확인된 국문 MSDS</p><p class="catalog-count">등록 자료 {len(rs)}건</p></div><a class="action" href="/{k}">자료 목록 보기 →</a></article>')
            out[k]=archive(k,rs,listing)
            continue
        cand=[m[0] for m in re.finditer(r'<article class="row">.*?</article>',directory,re.S) if re.search(r'href="/?'+re.escape(k)+r'"',m[0])]
        if len(cand)!=1:raise ValueError('archive card mismatch: '+k)
        card=cand[0]; n=re.search(r'등록 자료 ([0-9,]+)건',card)
        if not n:raise ValueError('archive card total missing: '+k)
        before=int(n[1].replace(',','')); after=before+len(rs)
        directory=l.exactly(directory,card,l.exactly(card,n[0],f'등록 자료 {after:,}건'))
        page=read(k).decode()
        for r in edits[k]:
            # Regenerate only the matching product's archive card so its date and URL agree.
            pat=r'<article class="row catalog-item"[^>]*>.*?</article>'
            match=[x[0] for x in re.finditer(pat,page,re.S) if ('/'+r['path']) in x[0] and escape(r['old_url']) in x[0]]
            if len(match)!=1:raise ValueError('archive old record mismatch: '+r['name'])
            page=l.exactly(page,match[0],l.mkrow(r))
        page=l.exactly(page,f'등록 자료 {before:,}건',f'등록 자료 {after:,}건')
        if k=='manufacturer-dow-enterprise.html':
            page=l.exactly(page,'연결된 상세주소 23개','연결된 상세주소 26개')
        page=l.exactly(page,f'1–{before}번째 자료',f'1–{after}번째 자료')
        page=page.replace(f'{before}건입니다.',f'{after}건입니다.')
        start=page.index('<article class="row catalog-item"')
        out[k]=(page[:start]+listing+page[start:]).encode()
    if set(edits)-set(groups):raise ValueError('missing upgraded archive group')
    marker=re.search(r'<[^>]+class="catalog-hub" aria-label="제조사 목록">',directory)
    if not marker:raise ValueError('missing manufacturer directory anchor')
    out[DIRECTORY]=l.exactly(directory,marker[0],marker[0]+''.join(cards)).encode()
    xml=read(SITEMAP); existing=locs(xml)
    paths={BASE+r['path'] for r in ROWS}|{BASE+f for f in NEW_MAKERS}
    if len(paths)!=len(ROWS)+len(NEW_MAKERS) or existing&paths or len(existing|paths)>50000:raise ValueError('sitemap duplicate or limit')
    out[SITEMAP]=l.exactly(xml.decode(),'</urlset>',''.join('<url><loc>'+u+'</loc></url>' for u in sorted(paths))+'</urlset>').encode()
    if locs(out[SITEMAP])!=existing|paths:raise ValueError('sitemap mismatch')
    return out

def build_plan(p,l,read,match,hread):
    if not match(GUARDS):raise ValueError('public 48,169 baseline mismatch; no files changed')
    files=new_overlay(p,l,lambda k:read(k,GUARDS[k]))
    if dig(files)!=FINAL:raise ValueError('tested release checksum mismatch')
    return files,GUARDS,GUARDS|FINAL,len(ROWS),len(UP)

def main():
    q=argparse.ArgumentParser(description='Apply a checksum-guarded Korean MSDS catalogue build')
    q.add_argument('webroot',type=Path);q.add_argument('--layer',type=Path,required=True);q.add_argument('--prior',type=Path,required=True);q.add_argument('--apply',action='store_true')
    args=q.parse_args(); root=args.webroot.resolve(strict=True)
    if len(ROWS)!=44 or len(UP)!=1 or not (root/'products').is_dir() or not (root/'assets').is_dir():raise ValueError('wrong webroot or package')
    p=readmod(args.prior,PRIOR_SHA,'commute');l=readmod(args.layer,LAYER_SHA,'industrial')
    def safe(k):
        x=root/k
        if not re.fullmatch(r'(?:products/[a-f0-9]{24}\.html|assets/[a-z0-9.-]+|[a-z0-9.-]+)',k) or x.resolve()!=x or not x.parent.is_dir() or (x.exists() and not x.is_file()):raise ValueError('unsafe file: '+k)
        return x
    def hread(k):return safe(k).read_bytes()
    def read(k,v):
        b=hread(k)
        if sha(b)!=v:raise ValueError('file changed: '+k)
        return b
    def match(expected,cache=None):
        if cache is None:cache={}
        for k,v in expected.items():
            if k not in cache:
                x=safe(k);cache[k]=sha(x.read_bytes()) if x.is_file() else None
            if cache[k]!=v:return False
        return True
    if STAMP in hread(INDEX).decode():
        if not match(FINAL):raise ValueError('installed build is incomplete or modified')
        print('ALREADY APPLIED: 48,213 catalogue records; inspected all final files.');return
    if any(not safe(k).is_file() for k in l.ENTRY_FILES):raise ValueError('a required site asset is missing')
    c={}
    result,current,post,n,u=build_plan(p,l,read,lambda expect:match(expect,c),hread)
    entries=[]
    for k,b in result.items():
        x=safe(k)
        if k in current:old=read(k,current[k]);st=x.stat()
        else:
            if x.exists():raise ValueError('new key is already occupied: '+k)
            old=None;st=None
        entries.append((k,x,old,b,st))
    if not args.apply:
        print(f'DRY RUN: {len(entries)} files checked, {n:,} new records, {u} link revisions, target 48,213. No changes.');return
    dirfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY);ixfd=None
    try:
        fcntl.flock(dirfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ixfd=os.open(root/INDEX,os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(ixfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        bdir=Path(tempfile.mkdtemp(prefix='msdsmoa-48213-',dir=os.environ.get('MSDSMOA_BACKUP_DIR','/var/tmp')))
        stage=[]; done=[]
        def prep(x,b,st):
            fd,temp=tempfile.mkstemp(prefix='.msds-stage-',dir=x.parent)
            try:
                with os.fdopen(fd,'wb') as f:
                    f.write(b);f.flush()
                    orig=st or x.parent.stat(); cst=os.fstat(f.fileno())
                    if (cst.st_uid,cst.st_gid)!=(orig.st_uid,orig.st_gid):os.fchown(f.fileno(),orig.st_uid,orig.st_gid)
                    os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode) if st else 0o644);os.fsync(f.fileno())
                return Path(temp)
            except BaseException:
                Path(temp).unlink(missing_ok=True);raise
        try:
            for k,x,old,b,st in entries:
                if old is not None:
                    dst=bdir/k;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(old)
                stage.append((k,x,prep(x,b,st),old,st))
            if not match(current) or any((x.read_bytes() if x.is_file() else None)!=old for _,x,_,old,_ in stage):raise ValueError('webroot changed while staging')
            print('Backup:',bdir,flush=True)
            for k,x,temp,old,st in sorted(stage,key=lambda e:2 if e[0]==INDEX else 0 if e[0].startswith(('assets/','products/')) else 1):
                os.replace(temp,x);done.append((x,old,st))
            if not match(post):raise ValueError('post-install validation failed')
        except BaseException:
            for x,old,st in reversed(done):
                if old is None:x.unlink(missing_ok=True)
                else:os.replace(prep(x,old,st),x)
            raise
        finally:
            for _,_,temp,_,_ in stage:temp.unlink(missing_ok=True)
    finally:
        if ixfd is not None:os.close(ixfd)
        os.close(dirfd)
    print(f'APPLIED: {n:,} new records; {u} link revisions; 48,213 total.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,AttributeError,IndexError,TypeError,ET.ParseError,KeyboardInterrupt) as e:sys.exit('STOP: '+str(e))
