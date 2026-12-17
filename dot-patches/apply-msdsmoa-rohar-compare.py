#!/usr/bin/env python3
"""MSDS Moa three-page guarded deployment package. Dry-run unless --apply is provided."""
import argparse,base64,hashlib,json,lzma,pathlib,re,stat,subprocess,sys,tempfile,time
DATA = """{Wp48S^xk9=GL@E0stWa761SMbT8$j;B&(v3ta#`h=|72466Jy-mG7QV|p)%apXcnv@mAxtyZzB&?eH;_*kHasFyC0Bp&2El_fMF3W2+!J+A>qm$+Cq5FjT+
_Hq(%VzqMgf<qITk7+&YWc~3lLaCjkQ3q8MuVTqow~r-N>Y?9O$Q-!to?%?yZjl6ED_HEn5ybMZhcj)M161|!{>*msJDCThMW?R;PfNi;h-kkSZfb{yK4=k0
08?c>6)M;)IF?+g0r7j~j{JAI2R&N!wdd0R-V!i*I%CmaP!7K<I|IxVI0rIvnzK-e@_-C?K9(O_NP0IpSgk#lss7Zgk{w`D0a`YQqClkStGrpkLv~3fmD1%G
d9+{X0frA9$$Tl{l2ZkB=oT=Y)kTdW8!aMhPqf~rFTe4p5K>o<N3?n0HSa9%v-3Y-X#&9*vmp|(9m@W~G@x67z3~z^5dx<7KrvrgOrp$$#I$~gAF71Rvdf`&
f)9(-KvPH+v5cn+6GxZZ@P|%Rh($=x>^NgrK{-PNfshDDq1p*fsX$YS!~0FY#!nyNrXgf<r5XE9JyICrE4Xg({Qg0Y>uA?ZxQy0>Rb<8QmyGT=GKDb|Splv_
p)EbmwA1~-WQ!4@Azl3F51ZoV_?EQ(?!1;zVdE+IND|NZ@As~q`1ZHKtrMrm{ONw2M7h6o<6_mOVN88RkN}xVKGut@HzBa!$G?LJcv#5!7Zwsr`#?S_LEG^f
|9-Q){02}MDpZr8pPAIu_3`96y6aBuFEN>+#au9Z)jk1E6n20?EUsU!DV%fD8^m?-Jz`L1eCXq6EMD=Ysqo&$l&Cg#U$DBzco>1_4K9yx_e<7S(!S%;8dofZ
Tx1!)s7ddcEEpY6%V3nz4NI9b*|oRRae|D1NROOH@KB08Gu(a12etTj0O(WOT*f=;Hr`nM*ZCLs7y?A;AOB?WcGO+cbtB9(u+55-VXIY$fla3sl&QS7RxLii
29!KyXbLuMa#w43hb<r&fF1RS){I;r02C-iI0GKZ{Pe%N_I(L;P_?saa{qCzm&;5bU%W@H^4q6ca|TO@1=gICruRtH7QQJQ<Ia_c5HXik^2u?`sRUz0OXW8z
309cK?ok|k0h>(=W{COYGERu?XRyw!h~6R_1mFL(^Zwx$U@Ekib5OfUC%iovw;{Zr)k*)O!?{RfEF@8gfI#4X>o0Cg9|>8Mb#hdm&VOpY&vO*3;Z2{kRfq}N
=sc`4b;(I?rn<&3UJBsDmPej-;t%u&eMsV%CKXnZClvuZf^-JV$BCATHoRcP+(Stv&>7H{c9z!{bdV;c3~gA%llqEm&42d#8R1zu-(QOkBM%n^w&n)j!@wlg
FNtN)+^|w@8_eWwK7C@8!;kZ~YC7T?pHbh7%OeCo0`z0IBTh_T4L(qFfUPVrE%4M2sEF8~OXiKsWj5jdt*%M_)V|4Ib^{E6byzS`v~nYLbZL=c!Yzkak8+xN
*Yx+$y#(y=X;eh=uXO;bOxCTTsAQ8sAYWxm2Ud7AlT!h=cSy}!+Y{ppr2(YZf2e)VD2BSQO7^<fyPDDnm&i_~UGhk!Tr05KaqPK8Qe<ztp;|rIfiuX+Co$C2
VRc$vp8uf9<G@wgQd4W?*Yx2UB-Ui98eDw;k{}im8daJ?X$#xfBD!Ne3@G!2n{To=QkvISq3T-H4nr1-ge`ru8PV^-chH1{Hw9#<qF5C7+}jU`cBz~|8Aa3X
Meb3Vw4Q(1<c5yr67C;W;JZzrOi%|)fX|bHYya-k0mIkgi9!cb5e-RUy#h`4#QYKx_M0?s%2!hrjGlz4qsd@f?iQN6G!}oy8+#thtahV_t6w@EK?u29>mm=1
k`-$(QT?W#eZ!`g8rA#X7m8`UinHl`{@61EdaCCy)F0fbh5fkaX@7X4imhVF1Jdqq2ZerM-ewHv=ZW@@18tr#(vTa_(cl?-g!aooa87nG6bP0f=3FNoDV`gY
poHCGr$W<O<NV!M`*oj18OA4robcmb>Lfc}6WPv^*XUR18#{Q3JRPj0sPy?S_(4(lmZ$Gc>f89sK#m+nD5`G!B4-!KEs>p#HwljIN&A`zMi)UoYH?cK&Ym{J
U*>>yu_nJAxV<Y73@N#$Z?@`HMt-N#lP~zwCnTWiuYf}~NUZvine@jE*br?pX29dYVn?(x>43JpPnE))VV<owgDIsz4@+Qpr-cc_pMfS^Qn&Ya({YI~TK;U`
!KKUCBaP;ywoM64W9@n4&_MjWJT|0i6v#*APV{saZdSFHBeZ)QIiF+Dyc7rwM}TDwb@!<+xTX150>krNa1e-+I12E>15uK!)JRXFykkZ*;%|4`J4^B4YKe7-
abmpmzG$ytiuq73dP&Pl&8K_y+$+}BRNJX5Z#{;rf(Y=l*8|yIXVnqN4`bhfdtG*|eB$Yg$_&$1iwY>wqS`#WK(8W+Z;UtG!bh_*XeLejYBP_f%EEZ`tW2~z
1@GGfHcN_64cz4d(l<Zt4JH9#_p!~^HIQ-uQPnUPs?c?XDJKQU?#LAK@_n!|JI33T?!3ac|5RuBnFdizK?u#gUk!%)00nnaxoiGeo;cZrK#$q5L+uF)PUUbD
%+^jIz)Nu)3~P58-0TJP`flP^J3qbHI&?1x@`+m({o16x*jq4zO71wh#XCOE=WfMeL3I^kh*fkS;HncS8HkQ4#&d32rR!wZn3dxwwrdvK(@wOk1c-Lx&0_aK
JZmUt8Bjq)F>uvr<p3n$Laa7a|I}WqNLmL)0*a%}yEYu7+CAu_f*ro|?1aul^^ok0@gMt>Fe$_BE$MxjEFi#nEuoQcVGeXFIMgIqA&8VQKa0vF7har|>^Y&-
YlLuJ*oahcZ?$V>3S)%tO<%X9#TDx3KSOO<cuQ)5*n`4)bK2gBNt!&+c(k@pD<wW6G1Azt=TVL}<(gpoD$UVupDZyX$G}r;P3DeA5HvYf%uUH1kk1T_Vd@zJ
XJJiilKOu4q2iTX`?pYQ>%>zhUCjdJKts5Y@AQ>4`teSQn{CG4xH$YCi>cc{mAvbWso!G@5{=(VEt8=T)Y^6$f0(aumNjQ{2bc-#xXCC3F?jdkb2D*XyInjQ
IH-L0E}=c%hu{0@myY#o=<U=}6Wx)e?;pn<U<u<z*JdOxstt(88e^FlwhvJOWE?mJzSibYrz6Rh@W$sKJWxW^O)Nv1llooxbrWXT8@_|V$nn0+=_LUJa?658
vn4ZhY%}+*vgz`P(=ca6r$FqKG9StG19?Q5&-i2AlY_9a%l-j@zm*qWr(O2|UlZ6%%5;`fPG(pFgWwZb)Xye-a)V+Ro4_toF}iGIWrJXSfr8e!@mov5p7C?a
>~bGEdl0~_Ctc0b5ka~X^V4<>*eJBN*7{B2FpN+n9NQ>ZtJ9(Nn^@)Dd*+3bh$5}(gJfu=K7tlpS68Kk6e$vykuB(YCyW7|CqR$mG)r^+eqDCP+?#CyI__YQ
YH0s)1(QE{GBIbNXCjcVFQ|0ABzKpNv7S`EXS-{KNq{}k62L8^RbN>wH6AwOTKvp)1m`ve+JafaCNG8tNys#h<81?mmV>|=$$_J0X`zNhTvstz$mt!H3;gF?
@H&vC$OL_mXgT7b_hjzjy-BpOleiEYHKO|GN9-6+*F%!Gq}zTX1hH!{g+lR1alc9f;o_1%dfZo0HU!pZx7Qd7t%^^?QvX4CVVXQ}le_u0xu>?PufY7reudi6
;D1x0Q~q(}no2CTI8IGT&vh1`=Hodn6#t~rdh-*dbNP4FXGb0yApa9-A^eVFE(!zXHx3(lb(_aaeOTS@u?E~t>5{DgGL8cN-*yWHG`^oDSHH<mwtUe=HX^zl
Wh+hp->qhX<-ZLI(i5@xVv8I&P73Ut9F4$e=Tu_r=xTkq-;ulCb`V4gZ82-cKGOy+<5!hcAQw*hodS(!Rgan8fI6{lO$cy+l1MUr>eZ(jM%}u%lX#9BL?*&0
(fWiAQvuy29+Xml8<+6k^J(ZpPCUr%^p8pA{n*D(Rpwfu#}Eq}bvdGoJ+4xPPORVsQ~8o`#NH0E;+di5Cyi{9HyAP$&LUhXtAMgLTK2}9T77*EHSA)Zn%7Y#
r>H7OyIyX9?eSr&PN}|V30lHcNoC;>9gk-U!Gq!G8#V`R9ToNej5W41W1tVe<+trQzt#0H%xmq--dPQjM+^h|+aLun>J!!3#=m<`2c~V6hlY+*j2B5El|Ulu
%l_19|7~icikL}%G(283SWs%Wz;*Xxy{ty`dYbSCk`A5T5J*k@Qr;@Og29!Avi{gOa;DN)#z)9Nq@Xo^6_;0f@8{M?V14ps1u77s_dX;gCtvArR!48f)PO`O
BtvppXkUTmgisbv6B3I<yLiBW75}a&JEF?no~gm}4s>l}`8d}`(<iM>AfN`7bbDMgoa_dNj%|pc4m06z4Q97I4GcvyTBjP1myIJ89ya8hHC!3O{Vg(#n{B4V
c%lE*+II~wSQ2IG+Jirne;D`=0amM&FUg&hd`KKUw|~Mpj6`bf8oF^em=it>2xQm<tf(7*M~{!oxw2CJT8l4unt12tEYcy=aY=wOwYSp3*|6x<#<6AbCtCJD
?<YUhr)<HOr=t#_);IKHFRs$QuH1TE<eeMn+Mbsni;T2$*>4o^Bx~sXY|3WOkx{2JdsMo84Nt#?nt$xWly!g{xI9CE$q!@ppz0u;oVXepY;qW(1ejk%Orz~x
trc98pC;c;`(;p_Eq9GBQ$M^h2xeOikdvWUBLWKkD6kyrd-gAOx08MLYE6-6qRX`$)*=7=N`!9`J^l2f<>Qm<>*0O+GHXR24i{*>yd<t9%n#TrO*CB|0tjoy
mTy)!pEG_2mdHt^Et}we7SG*QZSKnEwN1}<w8#CnjZgLtBO<n-`&BsrVs8<K$h9&4!A?j?U0^~d5ik22aOy@hO{SPh0daB24Hy48bAqp_kiTfEK4nXTv4*xo
UHQ|Ko)!7PP;QI5TUW5QWEBTW*`cSlJ>e~A@AD=Idxy7J2n_*o<~ROj?U3H<E_cY7<~Pu)b^7xRyR%!7_-aQ+R*CnC!L+<kUtjc=?^g+8_Rtw$yM{cwx<rsn
G@Pp)sukW}8^4g%rRPG)rC-feZ*pQ7BL2)}62Fom86mP-+D0fw(o?pE#;}WE*!*C#;<V3gyT`*Tg=9lIT2Jgu-X)8yF~`59!$odvO~&Rg{6_8_E1`r3_L@{C
^vqb7Y~_#ah%TOcL`4*Uyf&(6BX|(^N^S5D9R3SH^K1HW*z_}|nXvSguStD4_cT-K<a73I1>j3`nw5Q$Ut~*lZ71RS6pXmwd;Un%Y>3&Na+Md3{YtM+3Ug7E
1FJ#kHMr0eG2NZ<S=cLq2OMR%tJ)L)H;0SC=A!fxz2RVQ*4FNz?tfGn2}zUZw?x!0@5NLp;7JM6A>S~m#VIPGZD29Ex@ZG!8N(i)WC)P^T486&6Y3*AuWM|d
&mftVN}CuGoFB=`3hvd$?m2#5p;5<l@$!7L4$J;g8v4Z+mo)q9YU+!N0HH3wyP<^Lv<`CWk~}yNmx7lpykitJnt&}sJx+}zP5%2t(PI6PjfwF%xb;U<uGh%0
8gy0nuF)D)3(YQiN6FzRg0ou$nHozMNLEpZ(BIha7)F4jnVqLSi~%4^l@-=YolXyL$2QdP$_wH4<CL#Y3*&;~t*E~;&eqX#(HVBShvqY5)@>A_7lsijw0mJ0
xY&XwE=NWC+`%C@$?702g?WWlsFohx?M%d;26(oiOx}ik1)qnAIv;{MP(M0TrM~~P+K+APe(wU>6uYL2!jq4Lba?$ttve}vh80chWdowk^@yd+UtD0Q*Hl`C
V_YB1b@z#%5EU=5dM`m#7sYG`OIsTXtjr1KT(vZf7j_N(wlMr=s>-*7BYY*UiF+zc_z|nFcjDzZpcOBdODkrj6n!o0Hz~j>Z_k1e(6YU1+zjoe7PT;*;}m)@
iVydvyB;FB48g8c;3Ka|)mN^~BEG9P0>Y%kG&=s`yJer3k|-oF#H&zM6(IlvZ*#(-0c;OU(_QcQ{7-p2quu4~C9m}S0>lG#1H-2%B3<%eKNl-lm+|fvR&nn3
#Hf1KQWx@2l_rZWSSFpEkoEQV!s8Y89+G@=vRm3qY!ge|B663!x?ud&=0o(_4f1S<Mz~;M`e<sOtx!M066vqo7hiNj(O^d%UR!MvDN?y@Au4g&G-ZmQ%Fp`Q
+94uzm2QYsQcRHcGg_N^{%rBH&}6mhNM~NOp&Cyypxv&DQ47SY%9N7GAFiLFka)5|u;Ma{GeU4|%bZwCq5-k&I1f;mm^06h>lI-s-2b^CpH)Sh)jzJlzC5#;
i2R%Z;6r}MyV}%)XU*cx|73=-cyP-b00>k-`+`AE)A@Fg2<s74tJfaCpI{a?rNQ3*qnK@+(>CKTishP!`uabl-WU%0U08jiSma%$e3s6qfbVM~<)9XmTY(|n
6EAqOkQJu+izwGB;_m3U1R?Ko)PtXZy^RiNpzD5!Dw-_j78MW)pl}jY@MY3n^guHj00LE1es|(`G%@-)0V@B)ik0PU@GObfkLr->)+CXe?=Ibq791org{F{V
HLBl{RPtQ4_W`|yz9I+0hLIDQDx>)Gl4MKw3s?j8?hJESnkjaaLN}GvWpGn^flnQZ*^BNPu?sdlN|C3?)!Y>&m<dmd?{^;hJ0-N`g`Q0E920S^!!2kT>R1k*
m{?P~kUZPr9265`AsASLKY`^5=?IAb55}n<v5*=XRJjRyY*HLZJ&RD5vV`E&nD}HKBMoSx5BsTR{Q8&E0g&~X)xC!lVZY)*uhVAU6J+wwkw*sgek@fbqK_~+
LUPV-kcxgEpJTs@<JKYFbGduJCq`ODHk8<rX)ABcJTQ4=072);<I>Q!DSz$W!#k}m;cgF|w(F>uZrn{Sdagw!QJ9mf-z;RB;eG59V#}qN1!9%Xq2KX(ku2~w
SX<cs7ZioHkA@7F)-UXsmAx07ZG0cS?G9dNa;>5Cy13J)KobY$IeN>|O9r$n!kwaMK_9^lBV=YRgax7U2iKz#*YS7{e1uJDzt-yo1kG1@l^cK=$4}Bb2qG<i
&MsAY?0_8b&OPK8NY>bAJEniN9FP^rn!sdek}|)&2j`lzjd+^DPR|0W`G~9Bapi8r{355WJ))abSZSv+>22jahC_cCdwzwMFFtk_3OE?OJ!t_QH{rOaXQR5t
;1Is1YE+}fvoQHl*XUcfSN&!wocT%e^wUnnfWv#sz4H5#oOAA1TYMO@9wGmkdLwG|(TaH@7F!WX2uS%I=fVsAt0~J^^V6~uic7aIpxHBcqdK@M-1Oz@Yt{Ls
ttw#s%$DNfFjQ$UDty}85^GZuFcr51)G6}Ih8(9fUS@uaJx$vF2M_&NDw{vkF3^8IPI1ipP(AaXD6$`s=u69HWqTIUwaJ@h{*JXMnOJJT<|M==btT5S?FzD3
3LAg+=R(JgMAr(@58{%y$I2EZt`^J0@T?LwG)+H2LtRZYW=ujt)+eH3Iurxu!pU+&-{hZyE?jXeE3LCvfdw-EC8W<|{_Ao67~DbNu7SmgaOsyZ(<|I0kSDMq
Th8*Q<f}*GMBbtqf(tNarh56%HF0F-DQV(T4muF^t+!c#!e6$be#T{F#A0m>ST&2<<3{!@fmuA7uS#F|k@7vTOT4@m1q2<?q2)4Z1SU;$q$prHCEhQkTtM*c
YLZ9a6jq1a56><Sh0Yc$f#c7}uwueLnGsTbXppmiSK$U+GHjB2(rJhu<4zc<wmH${bN~eAkza9D-DLJ9(S!j<LLOZO-6)()jv}6AI-db4mWp^99u}=|gjF+K
SLRHhTbmEt-Z$Ut9d=dwo{f%*I;{+s*W4rW*iaW_<nm+4A_W4?jRZ^|!1)xVaXi%3D>$23ss<)O1-<1>`MBJuhG<x)0jof8|1vUUYVv=gPy8ae<<?WL)2G!q
FKW7_nMxO&dn&EhN?-Un?7__-&BpLF*Wx#tb=fsz{thq@{2iX&l($L$)JhUxQ;GvJB6Jb%jzqWvA<$X+RxXlF>qhJZOaB;KUp58z)PINbl`tkvQV5Vd0$5Rs
(zy>9QWT{vbG@Q3(Pcycmbcx={5N{GYXtB({@03wvMUK=?I>wk+Z%>W!K}gAQMA;ki_N9VF(9De8Xf+|uZ38WGbIacheOAO<>ZGtcImViCH~B<N8p<e5(%QR
+TZkK@x)K`+CNXw&+^H;<1NhZ9@=CDv)VD|N<LQd?i||F!@W{R1j(3j#BTofnbsK3i=u-F9Kx8mMNwERw#o=lJ#2@L%0}eXhw?i&U6m))-dr*_c5!Rmv2_<K
20Rn^zZ66k=hA?NObEt*FdoVWa(=KxlJ%vQa%vvTyzkkY|KnH+bJjo}iRbV*$VThbwg$=IQMVXQh=Vt%pj6)%SbO|}CA=Hv>aGlFSepoE`tQ7kXP>qO@*?l)
6a7?eN=7a@gw@|RXA}P;!W!q9J7yd+;RJnibr(CE4mT}a`kYA<S6f!V2m$7G^u4K@uedtnh>BU-OSPuc01U|_8~V~MeRfeBms~#g`PKfioZC#>`fhO2br1Fr
sHI5=P3AMxhTU+9rZY@-8YII=q2kepCvoXFn*Sta4MJ@uz!i$gyxL)eG{2HyKg4Jat20fJBpw*Z;IFge%-deOe#L8#LELQBI1f!ad#w**JeNp3YVjzXe>Y8e
?iR7mF`-q#hXCdzBmgpjS}22bjU*ZLC&Gd|UIy5?eeBde@P3QfQ7a*-fa81>937od=L;0W8ar4ci%U8%^8=qU)vk8+VyhI8GWM&(>^=$-%&(8>t*Mw6gz%Z)
okiMZ)~=o@-yTKV9W<dex|3i=@9o9EPGPX?Ph2Kaq0WhHS<F#*_EW-QRS0(QlaaFY)zxZkE{fvM*pII#4pJ_i5!`yx?+i^ne7o10aRvJY0d-LrD$YTb0>^4A
GQ&A;1g=9+(1VuFQ5*R(N4zND((FVgSlE5!g+%=-9qT(FyxtD)LdNoD!PP@VVD1<BprTpP0i<@i=(#Esv|1Bk7<pkau_v`MN^H+X+qFh>f#vr_xA0eI`GsB9
crtEp9|y6hz`O>vUB_2QJEBUw96Tp=7j%5Z@VE*Za^?tenpoLO832$<*`H27V}XSFY!gxHZOR9cT)?9iv<P_!s{bxR6?Wg0V^jX_$-FzkF;05*M1QXU-a7Bn
TnW!dCE$|XyD}5;`BZgZCU7J=?+ME;PFo2bdmR=gBkkm5YRf=s+h~^OeMM6Ur5kp3w@b#xvx-ryT5wpPHJY3M|8xx0*!;Av<)0>U1C%U$0=x{uL8O<iE^k4e
U*oMyzDq5s_Q4YVEO$Yok+aLCW$~p9u2RUM`vs#HUOKgJ!13yO6Z818)_u$Ojl*q!niRi743jyeopg?$``z?x$%ZALrWfVS3GLmGZwmEG;q?rM)evtR`al3=
kS==nbdQ$@7~T&WX^iW<7%`3BEFKblQI(xdWR(rT3VAjVa=p60G3vAhevTYtfW)7Ptvp$Vu{wfR^#f`W0>%OpPRYQo&+LRBNfMo37S4{#&Z7m}LPkid;^)~~
Md}blzq+yNHBkuf8&Vw%lDvT^1Vhgf@Nc-is?q7P##G+T`MX8WGtc^i1Z7W0#zX0XSi51v$~rF<TkMeq486sUI6;z4Skf4pI}7Nv4XP9p<-!rVbH-TeGoCg~
_BSi|!(8RsM%77<miIwpV#pSf<E5=t0X+Y%iplE|!`Uki-S7V&F)2wlHmjsP1_ecZkjtvdz`S2FjKW%S^C$v0%9F2FvTmBm(qk>Q{Qg_c2?ITT4Kizv5G-vm
LH-mYD+Lpx4}XtB4-QVQOXj{)ZnG+4fYk;6^i>(lS(}Ae5`7?+Uk9WiX`4E9UjYs|xZWpn#5{Exj%=Iv8QnxCmXXov272@{ipg|_-dKlAbvz@$7RwWSWj1`@
8W`aW<aSls>~u#SZ%l;L4rJy$j^{D5S9hGw`D(>hdGS!I>3x@_DQsYyImY|EuZPYV#aj;BydHm?OV0#~%l^nxUdc0cbAVF8n$g?YrcvWkt0o;ke@~8hcG5pX
0SV{R`)1Fa8QD~iSU9kBZUhpVfHy&Bj;Y+dv{aN|TH{^7kwYPJ3HHcdM=d)rJEZruXbOpkUT(<rYcanMh?Nzi_w?agbZW7-@PcF@3kr7wY{ga<4aojHx)+FG
+0X^-E~uw#<paH&%P6!9oMGmmA&iGLxI25W`fbo%ukyrgIv<2A+A9?ks}utfmJR_(z%;ku3{^G)xUy&Bei9u$lhDn8WlFl%R45(5@^cy-g<0C45>=nU@=Cy!
Xs9QgMAy1(LKw{m%(@{&aQqpW^l=GQvkRaIHSD_`-Cgt^WUj}m)K+>?oo|&W?oMN)jeWo;Rs?T$Hnq$jG$NiBz)08gdq4r7A~Uc4nNLBoZ|HTxP|xHhee%rY
$1x-j>7tp*Jq$dXKG6H*xV%?tAxtknuhSGn-mk9YGH6%FnIwMf6|X%HxFKXfO$Sy~vA;MTkM{StfF;ymVF}P0UOhH2_|>k01W^$oS-q|08Vm6Otg9n{OU;S;
w9f*Q-DFAyb7ku?gYt-55%M|)FdQ=`Nd6R_Zpyl4x`p3?e?nQsJaa}vZB%yt@?bjwOv@>{mTx$lrGqp5FSrg`Uvjj=zGWR@C0_RLpkf<XCD6_Fb1#IcZHr=S
Vg{4M_L9kC3E0;{*vbVE8P^zXFAZLZEN?*+&>ol;s6T`I{-BiJWtTB58V|38^v<(FTev92v^k}x9fF330CQfbZIE=rYSc+aoZ0s>Gj<__YtGGSQTEjc?sup0
42rr=PFiGpo^oyF*nZt)Yt#0TWU4PUc_vASH>{M)O|O5z1~_Q~dg<M_5WD(%R?Z;aG{>YQp=#t={e!krst^U9gl7@n{rMrUs2aq$O)(~hP4c;hDo)EK0V8X3
I0jI?EK=_s`X7MC9xxt<$^_;ktpwHKH#W4#mG+G+EnnC#rg)9|)Bpegp4e5n+AvH100E~$#ODD3mvH8(vBYQl0ssI200dcD"""
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("root",type=pathlib.Path)
p.add_argument("--apply",action="store_true")
a=p.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 root=a.root.resolve(strict=True)
 z=json.loads(lzma.decompress(base64.b85decode("".join(DATA.splitlines()))))
 def safe_read(q):
  if not stat.S_ISREG(q.lstat().st_mode):
   raise ValueError("Expected a regular file: "+str(q))
  return q.read_bytes()
 # Avoid populating or writing to the live root during preparation.
 targets={k:v for k,v in z["files"].items() if k not in ("README.txt","apply-msds.py","stage-manifest.json")}
 if all((root/f).is_file() and sha(safe_read(root/f))==meta["sha256"] for f,meta in targets.items()):
  print("ALREADY APPLIED: 3 ROHAR detail pages. No changes.")
  return 0
 loaded={}
 for f,digest in z["baseline"].items():
  current=safe_read(root/f)
  if sha(current)!=digest:
   raise ValueError("Live baseline differs: "+f+". Nothing changed.")
  loaded[f]=current
 with tempfile.TemporaryDirectory(prefix="msdsmoa-deploy-rohar-") as d:
  pkg=pathlib.Path(d)
  for f,meta in z["files"].items():
   def blob(k):return base64.b64decode(z["blobs"][k],validate=True)
   if "blob" in meta: out=blob(meta["blob"])
   else:
    before=loaded[meta["base"]]
    out=b"".join(before[op["ref"][0]:sum(op["ref"])] if "ref" in op else blob(op["blob"]) for op in meta["ops"])
   if sha(out)!=meta["sha256"]:raise ValueError("Package checksum mismatch: "+f)
   target=pkg/f;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(out)
  return subprocess.call([sys.executable,str(pkg/"apply-msds.py"),str(root)]+(["--apply"] if a.apply else []))
try:
 sys.exit(main())
except (OSError,ValueError,KeyError) as e:
 sys.exit("NOT APPLIED: "+str(e))
