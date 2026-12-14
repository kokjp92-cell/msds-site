#!/usr/bin/env python3
"""Guarded offline publication of verified Korean MSDS catalogue records."""
import argparse, base64, fcntl, gzip, hashlib, json, os, re, stat, sys, tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from types import ModuleType
from xml.etree import ElementTree as ET

DATA='ABzY8000000t4-RYj0fFmE~V42#}EhQq*}r3<!Z}B_1Pow-Fg|4;lmEJT0~<lEX(FBM6|_av<AE$DT;Bl1LtTT8X0`1yE!qR!`(F`6)BsRK@==Yu{p#RmEb7C0ivjLnjb#)xEdQz5DF7_gd%q<72DKZ>=4B{-1w*Y$=>C$DTi?7;B#?s|#hVb!KCwthQcXNN=_}@7(TOz255Hy#DA<cUzqYmpeBvb#L77{POy-Zyzf^3Tb`lR(zS3&##1~xAFBWFScGdSI#e_ut+D?Hda;^7s@KmoY`1<<6jn9udRl>u=Gajg@2s;cI)N!jEl~PrHzVT-B@id9Q+BoVy-D5m(fD=a$3mvvMDB>UszjPSYGOV&SAauj_~b9IlJ{)Fz(w-wuQr)AC}dv8#?zcbwBxI3x77RJ!siE&T%>{E`+s0*7~pCKDM&Du)Mmk{`T27R+l$ca7*{*#qOscb^dZ;^S@u(vKQ`I3`=ipgg2<DH<z2I-dI{+C9{102l%+Lx`@Mb>+36P&!0GP{*Bas%Q@KZL|%StX>mE^wG-#p@DH=c1^fQ;Y6(mI1N=R6`pgNOZNm`w^yYH&&+6PtuK0aC;u{M~6N;ca*YVri*PdNnUM$V)T<?B%_itZ5`r^-z9=zXu=T3``?!pIt`%&l416;qfyiUg0x)N7Bx_hCudG-3EKmW1S{qTDC)8BP}bGv)}Vdt~!TleB*3ukeA3s2qs^u5l9mpUKbn!}fOHZOm)byeq!2Lq@2&(Xbf4d0@a?k69$Hm||fy(fC`K3#v~Vr%o)SGzYJY+k+Az4)N}n=9lZVKtpw_+fyF*H<?R>MX3E!vn9ZF6WK3zIMVm#bjbaa~+CvMHmsijehRj`uRoN4;!9cI~RmD<Y->lpmMa;GhI~mT!qACF;S<aUDU-DCapD6GQp~?yynCl6Q&j!WEpV%Z5ubH+_qWshJA~-x}V(b-1w?{?^*+gHya$B7{o>U{2T3^%G`S7ys);i7~Vd+w!E>Ls0{pC_rn|g%Ikb_|Iz&mu-LJme0u=$;#8~ihlkzIFKi(k|F*u>ga7G`wRQaAQvIhPsEboG1$k54lfqlIxt#!SF6IQA65oT?nla2pXon-DPl<GyQ!!b4=6SF#6_IVJyo^OU*G8LCeNtIwn{~`iMkclKI*6*2aa<=Eqjx@8A9>=M+hR<uA?wQGK}Na+(%*gm(cPa8K>UT}#k?Efa<%}MPZ8j1&Q1yM#zZs5wLHT0)VTIh#LObIB5-51vMeN)y&a2d!G);7Gg-CHf_cDPC}|A~M)FjPh|wCKl_&r_3oJ!hyiZ9<VXWr|8rPbgYLVG)+~2%%ar48wsN~D2!q!VKwY~*=cYk#smDv64!7#>g*Gxg)EAL5B?%P67K)IY#)1jQ~b??_RM!9B3FrPksS5raKr88jZs<4_Y&~C@4Z)1fP$>m^$46IlyRn8KKx5)Zl<=}Ew&Px$ls6kl~olb}&-e*yQ^9LB_T(MK_S6iD`E_eRNAG;siYIS~pr*r3i=N_#3uR~J2cjYX>y<Osyz*~q$go_FAKGha;j2(Q0!w#Xna)j{d5MGio*~TF8$4H-R<(Bcn_aNvg#^^*Uma$U2P~P)Wle9Y36jZQE`eF(aeo+~OA9~!BSiC8orK}Dz!Zk{JxcTcVWNp#CcXJ5TdZvKZPYPz<FmgW;%yQ0531%|i&8w~M)vxer#+cUa#Un&diD)eW*OHQEDjHXS&Z<q8<EeR7S_xHch)zik;M&L|i&2B1XNYlRe`TPti%XiDs597mfFe&JCZ)qcMzntcK6`QVr*}HPzu)Tq^$(lBxYN0Pq1FBB%I4+wz|OCJ)_wP<L%bZfv|nEMZyO7Frg$GL^@%vTYct*!YH~}uo>Gc`ai4DNS!>3q_vr}s)52Z~!ly8r#b9OB)@!DH98cAyE4h>ylXlfw%U$uoS1X;(jCpAyhd_56RNV+B8CTgrq^D>sx88bxcws+LmlG0CmDT07<;7VCfSqEWGy;Ien@NrBkm>wTg@7ZqK4l1~I#-b^a(%M4=9Hr^Txd5o1h|y5c0r`X=r(U+uEpu9s)88s-eo5$he}tP<rJ7zl~rxC44?v0+5;T|P7j8Fo0q8UL0?8C48#8PY~g<TYc;t~RO@=`CiiCv@_dx%rv-W7CA#R0tx85$oCI~(Hpa0ahm@C!iC7b^FAC(KFs%x5J4Ao-MFbIxOjSCUm=Dy&o+RhgQl|?O`2d4l2nRd=wEHefy?&Ei`riE=FW$zsXa<<f4BNfp9*=E^bww$g*-?}aVS7r>-V1fl1j~5wLyYAuY<Awc-818L{OR7f)*{pX+vV=BFSI(BFQAY;kXrFJ<CM6RAmo5uQiZYPwM^U>m&ZaCpf)U<Bm!dwQ1sSu%VUVlF|NIGf=9(=%|53jl{8rgjt}7YCUa??5mdL0-x>yO&vHYEm5Q=5?6>)|TZ0glYL*CXO4~0$b({H#05wAZrC)EKN@aa{iH04~C;sx*f$AR!_VTf@NPg#T_mlVFvRkd^E%M%*Gak!^=Q~32Fp7E9p#o}-6=}3LMnG!Y%Eq(mK&N6#!ZL<btE`JbfQI|1e5&BqMJuDM5+RemmfSKUl}#m<2!8!_P@KYA(+k%&aJ$)|TDPbr4as-&#+~lP8zbCW>SxfRHdyF>p|0AJO@z7{h5A4t^g-)aUfw$7{R7oMAkg=Z_QHRYwg2|z=D%JePWZutA%o5`2I!+0FiN^rbWqotF$o-J>#|DO+wpDcrdp#C(!FAl$>OUotmsS`y)r2{FM+d?H7_dY5HnafQ?gj$lX8lcgP+NrVgKjCFY(8=&MX;u;?*c^t8?f6R^sYhy$<^iMgiQ=rpsp;1P01{BCT!P%=KczURvADadq&Ar}yn}B($e&P`4Ut7&+R@WTMSJA+rl!$6_9VfoT?Xk={lS1ZTLY+(BVy=x>|xbx78v$ShPqEZo&-Z78NfW*24-u+a95z1li+>IJ-DgK-j=KfBWT`IT0asqS|_xP@djh<3VTmPp?!Z(o_-5UJ;4a;6_0@6s!xE%b|&#J7&wi^mQm-tl-VN9lXGVO(-R*l3#)t5)bzWC+IT@$*dpU?Vh744Ih+l{rr}IB0I%sDxxC6``d{m6d2UuQ0d<%2ROFN9GTF`gWkZueW-B+BY$&&a0O}LA%%Pv|#4mc-8?>H#f}?)cx|Fw3*ztg`C(Q?hpKkHZs9mM_GHitZj?(o>{>qmq~CJk+PNW<ENI%DgbW?dZ}=W&)x@-N;XA<;Df72t|NYkGiqV0k$aJo!Pk{54|>23Zq|nH@D?TKpIruyQC*u?FAgBwvJ;Yx8v;Z3%@*Z+znNQaPZ!-gbK6~+n@ZTx>CGo)drE!h!waYSAH5nl*L)Z`_fMw(k-ykK>WTZUL;dox0~$>Dk*psH7Li7<LdjcGjc3u89D{RyJjDm&)0y#-i_OBi;wngjidNbXn&EP&dndASAy&;@W<Clq1EX<}jg*Ih7r?7I+lmf*M~^-DL38trgU42pPd;XbPZ~8R=Ja7;35^xn>qk^!I;s$JfoAtEcrKyPxm7~g7}NOfIc7bLev`~|5sR`(fjwlYofXAvrnGTT3BmdT-XV%ZR1wl?mX%=Ago8~L00Y)~>D5zx=<fsSYW7f9?5V2!gNts(juQ7U%a0x+K1h=o%O+M3cS)^u<5_;Tg=HTLM0=3hmLyn(G*CH(XmN9L8nHk|r>qx6C!9*v1>vf3+M2_WxL?~+^i(<jacy6M9yiSz!>>JgvPOzy{O=)IA0_H($F;h`wS$ZgmB$2W&P=Vzj-R8ZBMYH$8bKTjPgz%+Am0%#obU|)8Wu_Q2X7foR?Es)jx_C@Hpc35z!UZBPtML?pEcNDfAV>30Q<z1p{5?@`mDfy)POf7*jdaxR%v*VOfn?m1Z8dZVC5`xudA;KA;IS)q6h7cQ0IyJkVB3L7}i(Elu*hU&~;^nl`2NVebooJ+s#Q~U;LiX?RnJOt<LZ7bicaR>fF8E{p5b@(Oo>)Uv76lZwx*^JmO~O##zFBu+S%LvIpe3o|xa|l%4I3wPp)>*x`)|JFJA&^>#eM{*>7FAtfz~_QlbPZ!&QfQXIdkjEgQAo4L?lB@vwC44fbdm!-+ZI90fGjv?_QM#!v<(lpOK<it3a2YI!q9-5FmPCX9$r^aEQZk##xw+emo?z)L1ZTOrxB-n=?8tflUUYmAai}%S0C!o8FbVVc`bZ}w(Fk2c->uafjmX(Xp2GI1}TPsosm1P?;0iR{zA@ZGPBE)2U2|>xEp%4xM_Ma^8(~Zvp`$u_y0Q*OIe@g6Y=0(U#^B9Wqz`lwGWPbd_RhmL0oQ8@oNbNi^A#uI-5~@MPg6uCHvohjPr;xQRMM;r4v&uT|)PcsnM{yr*{^F0cgk0y}?{<E9os|COwX3_p?q>^gKh?B0!6!DoPYLKp4-g2hZW&_Mxb}xQl|P-vcW*<9PO+SzbW&DAizs{=uh4@}K&wGg_g<)~WaS31^p?>?_25OalHqr}lROJ;g~(bnQvxKvu$mwI#&@{LYcIS)T>aL^-Jkuu_2}ML%`#G-+=ml)esQsT@lP=Q$KAU$n`;bX@7+CPH22HgZ*Q9EEiW^1<PD#8vMSkR=5St5=MOtWe@cU7U9cupq*B2RXTnRc@8rcEi?Vxdq%O2PE0?}<<xEQ8*i6e>lr_>sS0KX+EkqHN30!#xC7ulDI@m)4>-qh`dVV~t=br(r=f6o<n?ncdcm(SqSUbU8^1M0|L4kc`u2f^q_%=1Bg32<;SS0sMY6q6hO3JospJPg@RL4{G%CKr>@CN_mKKdvH?ZI$Jvi0}QP_`Zd@;2$7oT=%~SwniO%>6>zwz+v6r0vKU*@0sE$FBlQ10TiKu-L7Sn!U20VXn_86x6k&3_mUuXaU0QSYkm}B~lQv3aPjm8wxTFoVOADo`;xR5?)9hb*jL*V>O71>`$#}_{r#DcCJi}RaMEOu`V8(P%!`aP%u9}6wE(^P%uSy=d>K`w8P~GiurpA1xKu4WMOw+b52rLr21%-&Vkj;*!ZPsbgeEri$pIV`&G;-`wDGtboGHT?sQ1Oa>qnev~r|2Nh%FO-~&|sGg~Bfs!;H~e?lOj_1$m2j|%EMxYF9Z@o}@b)OI}B9R=v7*~Wma5_iFVCnAhQ04^s+05`{`>{;8k$E?9ze>5v75BduH^ov169~;wa9c&U#YaVUnPFW~nU-BLk#jQs^^-?-(d@KUuxLD1YiHd=m>k@6SQ7O+%DL9q0wX!A&AgNk?HnW3-<fn-y-=N*LrsB!XjWdNszr_7>Wab{nk=Y@Ty^`l6raLaZf!r!<9j#d&18ofGoM1>`dkiG;BKZ_KHy*IG-bfo1mpsw3FJADhg9Xn`NxDj$7ZTXy=pv=e8V|wv@CG3B`@r)2I4sZ49Lw|5VcAbdat}C`kErShRkhs2S|g7V0@LZ5EmCM2-+&dX)48Y+YbZiiYilVQn9kG#RijPTGLd;^K@xtw1n0HDw6H-0?hiw|wBiFxE$!?`w8vsBbp1^6yZ;H@%_J>hrdFs!6T0aWXIqMN>$o>%n?CJNoIZn9TAHUjnvOlPUTUr)Rq1`o(Fg;S8$lZs?9o)MK)aKOoF%Q3EiRepn5n#~lnwX785vS$6h9pEAOk_w5)4Zz%2*Er(tDz`r$dLd=>$=#W-dzmCGNjj>M^49kn|<1*(uUPwyZ);j@CJg#TLmG*tKvO>32N)u2qzz91Y`?m4<$KhChNM<$IGV?G?xcP2?y==xVBp$w{XK^Tl|k4grpJi}o7%{Nhfw9zv|1DO&Y(bEx&>nvdjxUjfk_Eoiz6qRK1nw5*y&U%6zf;mSC@$COH2b&WA1tvcxolhV<23MNEB=B=DI4{<RS+JGpOlnW~=;bILCCsPhXs@3gRcY$<dYtQDQ*+R7`@9}NDV`fmY#}2FJe2%+Af!&p7+Thy(Hh=Yg_r}A{=a*ZXA76j;;BM!m>k~#wk7*&!sxT!oQ&twKgo!pdTlZLh&`YE@+00Zzf}>rzwB_7D)GDW=mPzttO_Tw2xu%+(FPs69QU#NdJ7)(PL!cQeMTc=?W{ey2#M|N0R3tum<v=;@G6T;9HRfn1+-WBvBoIukvhuQ+QjEwY16zBn@tv)bfi}sKCh5dj0)@3HdK-k~HR@bxs&P&h#MUPPDqErlX@&4qv`pv$o`j(IsUNgp@b1G)gRRAT?wZ-$F#ARRM~dAqrIl^*m@RjvrnI9*nl027535J?cC`Pe>cDi?#nUnZ(IRmgg=9Gv%Y|E8O5`cCnuMxZ3u{;jN_$5t)7w}yq^1ol+hnW^#s^k%N~$VT4#C2HioZVJJOzAo4`dGm`t|wQBKh_Cud#^VRu9nLONDT8xB&fDJlYm-+UyPL3qmY1Z9bowOrFuIy?*@mx8Tx7M^S)jt!)X>5<%yVLFD2T0}0SfIiZr{hH>Qanxc@FRa<Cg@j=esVh8FY{k^+!E@q5#@icKR=iH%!xj2IP6Ku*+3$NUIp@U<zY^Rc?I;X~O#A6~bom@z|Bo<}i0Cc8}0F<}dN-k*}a}c#y?vl;c8hqeBKnZZC4m3%Z-~B;<bXJd<qe42rzcY4x$LI*H-pw;be!s;1w>&fcjgQcJrf`?2{-d#4WB1ofVA(ck9+-(aN@)UTb&q+6GTR!wb2@0rp|T@O(J~>p433u^EogkI*$7!<kf|U>;8c_fQox!+FjlL9%KSc&JwFcF^D{^GG~=~=n~86H%HhF4_EA6ZNV1lW6>hTORTh~@f`gi?@#8s+P&rrU!M>fOMFkkoCYcHiFBuTdTwqZdPvf~<u94|rYz%>x<4(o7Lx5~`>IVb+(tr2N>77=!Pd@7Y>OOTqefD6uZ4LLdPnFf>wdKW`!g{#eCtAf*G;Qf-;?h3quxwTji-gsqRlTNOV_yVh=|WQkb!OJ`;DRn<{K`Hw%0oDCZyT7)4EHG|jF;8x2)gc&-la9QvY3;Ow4AR}w#4APR|Yiy;PUm;|M+_Av}4S*y4QZ!{qWAf+Fo?@=>^*E^;?^l?sWeBy+Qmp_YC14HP-#j-A4~-ujpaicmM4n9%J)2m&ubxE*nAq4$%7r>}x_1qp@3$*(LY!sr%8N?sqTVg1hbPcilI^w1|G|t+(cY;<B_}R#DDc=>aY-ht+(do~;Xucu1gpZspv{cQzLCNiWACcKpw*q!X$6YU>Y^&CjH;ev&`8f=4_lpIcimKUzQe^*fn+HNTyB?{{wBZBgZYcE8oR`={=^??3wDA=PQ;cMn>RzP$eE-t9qXk2v1MuILJgF;leCRV1S`HEjzB<MCb5+-j{{F19GEIKH&LW}5=bI*Z6-woIkuoRHcBuQ<<AmVqhU5`x<kSFm<_z}#OCS<kgz3~O(e_0}s?R%?DSq&EjKwC5F14OP9;+D&QgerbJ3ojS#wXRgiq|A|rjjlE)MBP`L|w`TXK58TCv7s-Eo+jr;gh0gu=35ZB9-4AYcAO5n{xqXF3lmGSBQ->s1-zX;eRG1u}ZF{8m!&@}mgKh);ef9MBDEIauc<(Ft0mUtvG=p;uS8l)y7*qP}eEw<o%ZuF){=9?4$J6Bqv~e$LRtj3SLI(%y#U2wKTy`n~zuHL~b>%jB=_=6YfJ&2sk4YjovVwf+Bd;{{L~<7ke!!~wb)mU`-rL~smE|)6|17@UI{iwUJJxy;^lGh)!gTM;o?ZrQ3YvgV&L4-*=87E@N<!i8jp}-h*s8bU&QxpRZ70e{Up^q#@WBjFDg6;Ddki+Y$Yqt@YUDK?fgM^EXFP+oCFqny3>IloMbD))iqX<nUTgY)rGa3HwvPoR4m#sMD}4ZLWfHQ?7?q@|K76qG-sRqg5v}i^Y0tmLn|&>ZU^(Hsr-sXcGWJBKc`P!`n6)Xzn9M1g?j<>8<|HHckU3(Z8Dvd$gwNjW`wZo$laI=96KtR%${d&)i_hwmcG*{7nP#>a!GfY$3N8dMXxm03i?zb2ETm_F!82J=A#fSJtvb&RpRb-e)3y+2gG%wQf7txRozCrk!|-t1Z~ulNOm-iB1X)GxN=?ofz~ukEgi?pkjzDqb>=rBsirH6-Z_^0G$0bA6oEc7reum9K4Y=m0I@iuEuK*}>Z>~0NLQU;`XRWN_xu`Zy(lvE8EXn7{2q)iKUVa+|y_x7`0)MVSXLF&Ty@EYA$|$>6^AJJwt+)GSp6@-z*26Rfk1b<yIlX!EAD&y<IL}Xd@0GQ5EKW92jt*m4J*l+r!C5@F{`N{a`NLgsrlz5H?zg(vZ*KnV&x2^*_RC$;bicO@HYoKF-u?7rL`Q0!Z*~8Cz5C(K!PcY)-On#PNrRH&G4ZTQu3TytYRJf=wTvI7X<RAEaj<Dw!Gv`+$ynjM@l`t`92l8l0r=N8dm2Dp4YaILRb<$h@2y{{QD}X2c|x1eURLXwcL3<G{g>BH{X@&>dC~gT=DW?-P4B{Bzq#AFc?n0Gzj!#<Ak<vlrmKf=zIpX}_r}BSdlzt1=bdZ2puYS3o_TkugeRGMz-7~YJDf{LCh<0f;H#}-w%;3Xdu;DEqo%EBz%bJy{@mLeOKTfTZ^W_&v=jJ_mvB7F<AF5??6}XzOFHh<@tBU6+#IkI^p!8iJuZsJgFNn1a}kc!iSL|W&L?4&jq`~9&o!CZ@o}&pQ}%aXIPSkoKl|PJ<EQYmFVHs*$7=t$-8Whx>;Lza-B6|K>b!Sxpz)~Jn!JC&?#jniYav7`47emIij14e9>b_<>1P&ljK&9V!ITAbt@70(B`d3u*#nb_M6ni%mEs+avw?`U$rMe#v$(MI=2;4N__^g;7t%slJiD^IwtjYLc`5a16Sea9FWt6OF9Gk+mPhyS=lY`u7pODlB1~}a4@fh_Q#!wU*y`N<?GP^+9~aJrrG>@zT3IYh;Twnzo%bGeuU_m;>mLXLBVP}Mfos$Y+PQa=s{5-eyTib)^LvJYkupYDwh+)XBkfb$Bz@e;fyOH?dck2dY?wwi50CJ2`)p07$gp|s;pVTebU(dwK*Iw2=EK4_v3iv^BB@%nNm?^U{VL2Vkm2zIC#B*x@}fYNosh8r=Gt;=RpvFR>=;l=8~7o^R*`H~JSk^m;93e+)q%t7migN~`+t4f-o0{n^Sz(9PM>Le#)fqC_BZ>7YwNLi9e+{3Wox_0Cz?XY$LzQ|oW-{aXl=c8Q`lI}{^9k`?Q7J<MYBil(Jl_nCM}n)^(4$eM5{aiXzgiixOeA+D@{hef2kqW7yq<19kKiArAJ@fY)<{p_geUk?#-*j^KM*ddXGN6)A{HcrS0z354y<NgLv50FT^4%K{%l$S5Z0dqK;b0J+@s;!87e$<xt8RYC6~Ewpxi#yDD?C9CAcjQ8^D0*;>iuvW!mfV*Y;#1OIuxEdh$ZeR-PJN!>bd1Q}%h&8xRtuber3W*|sxU4LTh@)KKE&oXH2{RsP9a}uI{_s~tjXxx|SE&Q<)PJU2+I5GmHUw&&Bji5WX9%}bV)jR3Np45+#6bC#MS$_~hQLmZqi;Io!|I78>0G@%yJqUuWHbHPk8gJ1w@KKxIFK=~!b)P~N{o!QxEs62@$B(|axcRF~6XQ~lRvN29GLZ>{6<wnbZjUvqJp{bY5;TUZB9!+z$;6Civ3i@871Bg}r%NIY5jiW-N>CbF*RN_B|L)@wDK{EjaD~Q8{`T%b=-GW{W+7*H(Ua8%pQJYUXoLUwa75I`w1u9wD{h;~Y^jX{8#LU3;V<y~|J7fe?(=Ol^qc)@V9Nk;*%@TE(`M0w)TBWzP8aE`Da;q8Tn@ok&m<eKVN9X%sJZ5dKwu0FE{&yT7DO~&q|7~|9Vmk_E(+!}1rC#nN;xNLHhgwLA_e*pyqRb#(H2iTYybe{^#8mwg4J--I<v7-RuS&6Q%A&hhji<umj;Kenx^AzW}{Vm#qEE4I{uhVZ$?%e#Lu_Yi?pU79m(EegLK$m3ZIVMz%hSy`)K<%{o=6$xpO6+?P%Ega0{jj8L^~j&3H&!&>mJg$?<C=k+9)`7anWIm8Pg_P4FTs<8zQ)n3Nr(?J8MBxQV7ZAxx~1%i>EZUuVqf@?t)_yC3;$yF+`x4^YBj!#>hxlQa9@_k-Z5IDNWf>Vc!B^48g=ga)A#`)2kL8Xwb!i}HZR)r_)!d~9JUmml@MfBu+84Rf2Fmb4^oaRRcr%F1iyI{09+s!2HKxuiYHwM$VN6^-GZdnt_{DSNH|yDU0aVoa{q?0C=&?!+u@km{<1ld*~)PlZG9XalzEjSt$zScMDGHDh<y7S_x8url|f<_Ed6(QqytJUIx#5;svelbJHLC{IgUM;mD+Atg+u9bZyZNO!o-Mkbqf*tN9+bevm0Utk?VQ5*W7v7~7>7MuH*wPrQHoo|G|JLIUMR!E!4+FV27%303A;AvlWZEKJcdDlf(gij*xl#|PPKs_|(Zd;{FFtn$0a=n5EzcIqeC~Wq|1X(51*6XBz->O1RCDl-&9bm-lX{|EOQBk9{KCT1*`C|ptz}xDR4<QL_t@kJ)=1_Hk&PXy_opo~33fjO@3oEiTTDzcOPGv?*+3o(+2jUg8r6Pu;sAZ<%?=ZP>0Visefs2fv)jk=`eaT69UV|^9WJ4oYC?f4IbirSha0p4(!%wny)}|N=>Rmbbrb{$@P#`XuDxGyPOXW~;rO*KWA|St@C61+y)m2!E3t@o=d{GycD4PCwU^2c_48lujprF8$g%Q!CnEqo3rNO#rG*!^38dnt*ou@r|@x<9k=X2GTQ`fHKiWa^y9td(-ahe!p2VdDh6cz*X&{p8qr2=b_G5cjHNlWh-JVVZmLl{P(VY>vE$92k!8UhaBHD1ONXjKoTDmMu4EO;|yULQrwh~!oT;6f|QLSot5LD<6HMXHh{Q!c7%c+^^=MkKxf<ng*y;l)KrK$*|XN~fVoX|KdI^j_6e*iSkG11casSrlov-z!peaUEUe8V_9Yo2*)AWtK7mX^_6k16vhtzyg<s$pWs+Vc4v5VuNLsWK6a&HvSk1<5zAO{IOpaFby{dJmNpvR$Xc#5iw97mXnyqOIaXW7Hw0i5ieiyCudC~RAG;yvb03%g#9%`By_kIE^4yumxVy4z~+PYHt}dvW<HZI7HJV+fkJqcv^iK6G;mRpFgghV7YG1oqv3Z()CyXXP*4Lvz$uCgsOGqBL&QD@M~LJDh@o($T7h9{13WZYMjJ>2)F>K36;CRof|tk`J*v&SI#^cKxeD6TRwB~XoH9jIg#7KYq9*UwKwdB*nGlOXe0Lmv6pFAQ5K5Y6b3G0fqHU<kpk8=EB*0@1mIb~M5i*U%Er^`3N5IR)*e@%^3|3MFTn^UE!n2AX0uL;i5{ai|kP!+)C`PejLPaWw!b20m>~YBF3*Hycjc0)qvgEZ)v;%kUmlYhaLp7#?0n9W4R>iL)Vt62>Y7eU?SlzN3ZSdBHj7SC}NRErr5SD=zTJ05tsUV7?LIi5iR<`3C-0R?s&hQTj!6$(l!5I>PD#|5BTL@PhAm@OG<Pka;1fdfuAWHBdpQpVYP-mJk)GE1HhQixk?u$Ytt=FY#Qlf>^`DiqfA~$&as4Jp`kBDxW0rLpPhHK^oGF=7MP%X_i<2!z65uOs4!pmeL5>>)WiT(~Th*1G`Wf0?IK|Pj?i#;rm=oVypn1w}zo@y)}8Bb&3Ceg~EQw}NCp|YyviIzA35)lu8v?Aef{j~<4KbCW#D4G-y1o>ODtOz0+kr8f$kf<g2Ye77L%^Wg;Le3yY8!ghE(L=srK^*`E!6lbTa2ILMIN`VBJl>lI-Z-9s8S-a1aw))dM$Q+scmtvvLtbOOr*KR#2I7E{0QEW)H=-8`Br013MtByi6a$#mwhc+WBO6x(o~<?Tz$2hl98w(uXhl5J9Chp>hd+qoI1(k|3#|-pP=8^ltX!DJiQs983CXQOvI8C4j`Jy-z>)*r9a5<EjC-4zG2kSKBuHpJ2wIg<C;<j1!3-E}AObkpf^Uax7(MC;p*Jy>Aq<FNkeBq!0->UBc&LU(^D7^ano(6;agA!DSFVL~4tj@-VrU^qUXAjVxG5ZR$Tu7~mqQhW%0Vu(Vx}UmY{&VUU<?F!5E7ArahhF#Cx<s0+VUjp!117{7!KS3!k{~xXpR8<tdv9Xkj0FUhKPo&g8+eK1(IZTY$$O$!cmQfmln<GhY;bl%Sbgo(Mnt(Qsfj8K9e)mn3eDzM?0E|AsfO%$R|iY2uvyi8NfP#v7MJwaCiuuMsCL&mBc*qCZY(qhh?%ll?cIA!etz&9H0ev^$1l6AfTl~al<2g35PIFtwcp69T1Yjc8n^hbD@#Zp!^Vnv<Ql}tcXQ|c1VUC9%V$}m7yqsS_87731Lr4&j`MQWx)ppo`E*8LB$tZ9NQ!jw{r?DKIjnYq7wy=WV{CZpnWXh5R``~3W!*Wf`x-c{;3YUBpHsR3XAw5ZZmOLcf1z>DHSf#c<w}E0(`52B>+n?DBnCv7K-_*D5F@gPY$0!1mVh7IqZj%wweaHuSn)_D!c(44~(V=PI?F44KG2|htCw`TRa}nAZg_%{G_%hj!GNy!^!*KQdtq%l1qdsA1p1X3T;k%+e#W`NX&-|3mOY$ml$3<Ag~%#BN!VXV1{fsd4o;F4MDAqVE8Z%&4Q&Z3c*UjuPsAT3tmtL$juC(NR!`drp<_Ou?5rjLs*`?gCFvj^a6p2Axr@2B`~d!K4cR=CBmWSL{IS>&Vgbu>8nJ@;sr6&AXX0L<;gpo!G=J3WE_?*!3m%tBXeX{L2?8@9pE0Q(h406Lqf+EL=Ub(4Dp5L!xCol)=kt70k@{e!yqXPoE51cISS(tneY%1aafVNLqQrttO6`l3JFn0ahuGL4JU3bLuC~Oc?mJkp<`)}^BR!h6yBB6IPL_cLO2E)p~bEvSds}u?1Ki)9N|$DH@85HLYl7BZ4S4oG%OX-CuryvO%zze;)+}VVhp(r`5f;Do&m61+Lo0Ml{I+*ev}1&fY@fpqnWAf1*8cWNu=zO@WIjsISId9n)gMG(PD}L=uU`GW+*RDUP&Br13*d$ypYUP_h4(DemruI?1I8Trznv~4xQuR?+%<73d~Ul9x8DNUz68Sh94r6Gss#bE8rK(2g)32Bnt$qg5*alm_zJ>k~*S)!g&&&43q~KdgBJmn!Fq=^p{l7BpO`bBFHBQ>r`P?h^`cT$f#b%iUlZvNsvWTh=PJcaELkDTWrYZCoWe>aRU_rW(KAZ=t@Bwa5LIFkW~aTOX?jyE+FebMFI@NHN1;xH;8xULq0!op*(O=OL4SNenk3$%135GpociF8lnWzkxT`O0MV-OkwP_?55zF#7e7>AlUM744H0j7f@d1&O$19o03{(TYU-T<`9(^>TYF?<_-6n|29Jmw&{xD^+^}|-w2TmVuf`JyBqE6ji|FeW9NmLc;fDn6VvNfJ$18b{yuuSjQxGU*e@K1EzM=P;xUdQIvH+g&$iR?{Qahz6TM5YhkTa5(OU@Q}6z)PsG9H&8E#n1|M5zsV2+I>!Pym)I$ukSJiZI6!d=0{kL)vH1t`cO2gF}#Z7sW%@D+7nXJAp+gH`<mmd2%@3E3v|0XHR;@fjUt;CisAnh)c<O>yXNMCgSTEt)>bJCo+DDN8~dxtj#CRc12k#!zT>*l0?=7*FcJ+x<#mUNUL~<&@{Kf(?PqzjR1U*fZz}>DMAd{aN-<3+LW`<Y7+>7$bMPHsHKC*Dn^43x=MYD2KpTpfs6wJmjO~?Ewmp3KrKU9o;)839Gffxkqh+>84`Uk_(=%9qycMuSB=Tk&;eR64Z;s-Gi1A`w48vZAr3HkG6XmP-hvvxpn;(1@b1*QAgOnP2PiH}V%f!#qH<u1(4N}hfdi^tGWgi=drchIjrx+Bo)R|F2zezT{7{yMCI$+ajQ}TTE{(&W<+}<5w^Y)Ah`?Q|81{|HV^YcIg+?Mxj(g~Y3WozxkI@%Rw}ES$QaQ=djQ5vNiW*6b83=T0IB-K+Z}Px5@(oB}1bLeORZuVBt0+QJZYtp0h$FPsTqOYvmT4h@X+i#sw=>=Y21D9m;$Rli<{+aWj)|J9fTAS9ffK3)<OWrXtHC{pl_I3*WF7QcWESa@!*j}TuAJN_4nHKS3~%#UQ!4=SW%4x;-Yv8N@-s54M)pe3h?3}$pj^u`Fp9Km@-)rPaOPaWm#865g9Sp$Lb4fcAP-S1*?Y^i!s}482to>st+Zf__!`)9v%lkDw@WpswL~J6xhOO=CW0UkrzyO{!vOH0Kp|xU*#_N2M6lj_&?1s6&4$!tdNaJV9vR9Lo9cBk41R+*3YO{6hzF2U;!3`F2KoSQ<w<LUP9ak%(AQ)mqPyRtHv?P=Bp(4!7TYUm@EZgl_*?{24<2FxLDZ81M&vQH>V^U()(A2Q)B};q5*@Uo{S3o>V6>2ja}aisIuRhEn53?#z$r>+1^-4kq!tK+Oo1R%kRfpgFOeZhFx3o(-A8W;5}`!y$q|&O80wLswgET=Vi&?a5hB-2umVM)NtGT%8i~@7Bhc<_kMD^?n5hu|s7^?5#2bkW<Dhh*aH(AodKV1IgY`lr0Ha{p5YJ$+1+3Emrcv#uLy#5-b~JUnA~M0~$hrcxflLD<#so@5U1ms5$SCkT0EB`}vclr+15Vie^!qqkzX4Puq9Ra<)U>G~cnYYH!S8u$W(FmumLrhXNWC0^*jRKW(S8Ga^&R3_N$!GZBLV^2)S!bn=n>(-BDg~!kR-<hMN9Z}@Q9z5hUHdh;if@$xbINw2!#Nu?RfUA>DML|2>(YEtBI*ZofFAZ71A~cSvI?OSx{q#idM&d@{|7u+p*`+@9F>m'
LAYER_SHA='162f1da0f7eb481c4a0cb1a764f258a9e86c0071557ccbeb5fa81aa2a1a74a1b'
PRIOR_SHA='8d9da930bff4c5ec517a53010943da5fd653062a0a8da6ebdd9d521f14fd58ef'
BASE='https://msdsmoa.com/'
INDEX='index.html'; DIRECTORY='manufacturers.html'; SITEMAP='sitemap.xml'
STAMP='<!-- moa-industrial-20261215-v4 -->'
OLD='48,169'; NEW='48,221'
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
            page=l.exactly(page,'연결된 상세주소 23개','연결된 상세주소 27개')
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
    if len(ROWS)!=52 or len(UP)!=1 or not (root/'products').is_dir() or not (root/'assets').is_dir():raise ValueError('wrong webroot or package')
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
        print('ALREADY APPLIED: 48,221 catalogue records; inspected all final files.');return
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
        print(f'DRY RUN: {len(entries)} files checked, {n:,} new records, {u} link revisions, target 48,221. No changes.');return
    dirfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY);ixfd=None
    try:
        fcntl.flock(dirfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        ixfd=os.open(root/INDEX,os.O_RDONLY|os.O_NOFOLLOW);fcntl.flock(ixfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        bdir=Path(tempfile.mkdtemp(prefix='msdsmoa-48221-',dir=os.environ.get('MSDSMOA_BACKUP_DIR','/var/tmp')))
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
    print(f'APPLIED: {n:,} new records; {u} link revisions; 48,221 total.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,AttributeError,IndexError,TypeError,ET.ParseError,KeyboardInterrupt) as e:sys.exit('STOP: '+str(e))
