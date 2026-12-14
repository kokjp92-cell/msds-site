#!/usr/bin/env python3
"""Apply checked product selection notes and replace two unverified direct download paths."""
import argparse
import base64
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import tempfile
import zlib

DATA_B85 = 'c-rlq>2p-qwdntqQ>63?muY&>1IDBn?3-J*b1D1z=0lvK_GomG)VgZP#Fa{lL2=oJl*u!SWk11#iX8_RuE-e2xE}uEKjnQ?xBiE>);T??B{c%XAR-Ey?lbIZt^HeT@3Z$hzuV)Q%{05`z^|(>&HBm4WU4ijn+Ydt&M_se6+&mV|G%1h_U#!wqKM_ubCtRFoUy=_4=Q*WRZ7uvXEc*4NohhzNgJI)Hkicve3bCodX`-zsmf>YNYt5frdSBXTA#GeI#OzhrPA2wQ{Y|(nseedQ6+eUEB5UB^{@B*?yWtcF*)s~-hFG&f#R(_?Q?hA*XG~avk$&cxye)=J?<tZTpXX9+*iocvtvbLst9f(zybJw#y6(iY}!}MO;z`uO7EU-%*5tkip3j;UpxAXH-A~Y@jqXB?Uny1+837E3qKZG2vQ@m#*5X9ms?lvwm!bJ_xRygUp;*6-`{-gxhlDsX5IKimDtL6U$<`FDPDWy*c-)9-xo&@zcG*m95{aL<?5!nna&+2XJ@Am)a$2DpWfeeli}pt)PAUNeQtW9;bMI{<~k-oB;OC;t9#!`Gvj$Y#aG9hvm+BZHB)cS`TF!sBhH1{`eZXU_q*nFmCA(kX@gQj35(W+&)c8fZe3q$eY{lszxO_=ZWy0x&dxwO<Bh3q(_LF?UteyYyIHJ!`(69Om0k+%tAA`=cpsA4U%)l1|LgtMSAYEJ`_{+btlarv<=eXj<kp^FDpr=4+SeA^SMIj2%onSl!nZrC3ybafJMGUd?|*C0??H)nnEbIWKP*BeS|4662Aj3@k2_TbQ4658pdql`I>%NQ=Ap`4(~OZq-FDUJw9cS>S8knYpZ{Q_UQ{==zPi!6ex?1%C6smh%I%IWz=5Lu$@0pr<<*6yQd_Pp7Ibyt>-Lp1&>&0g`EORw!`&Bdx4%5oZ};}nUC_v4_0LNyca~e1Zgdq4u5F)NZvSw%{o!KwrYfV3n&Dm0*6q)3pmM?4)|Z!7zP+{&Wc)c?SilKL5ew1NRn*b;kC#FHTVLEQ@a*SjI{8<1E9-FWEZo|aa{GT@!t6Ft<lpRDkFsAKs|hl!$>qV~wYiDe@!FfsR2;7aRO~%6H*u<Xb^O2Q#^ZAvsqwFl!F|6vR={WLPnTPFF1MGiwJu*SRzJGAdSMy6G>8L=T(p*Nv~PXgUiuuH8miyAb#e9V&7!?<y?y@ddW{AdK@G8@sJK;KJ9OI^W=+tx$rQ)k{?kzqP^xiPchl1yqBZNy@!8a@Gg@bai8`TmP6%Oyn0i_F+G}qfuf5WkNv`&9zj&htS=C;D=|5{s)QE=9dr=T`@8^qJ9-FmU$aXX6Jvj6FEdyz+BVK`8d+YCg+O1JA)RWf5GmuhWPr99~({1o_=sJJFGPSSY0en`1f{uccgzmJm{3&)BD1E7zWtST07?sWscDhnwTbB?{*bh1wx_SvtuH3q~MFQ^(wOw<%+f_Se=K)!K57l~DeXN?WQmU>hpmKtIT7SI=thyhq?B9iYw5Bmiwhbs2s?f%owAi|_yblt*-Ma8Y$>~onp;;TexoG`!zV*f8%JLZmGZ@X*N09o}_uC(S*HyzRb7=l9z{_TCU4neRgFCJbn#nTx62}AGrz4?Ti|bh2lO1aJhS>ehZ}#oU;}fa5=fLmwbc|iIPK1|CS>{AAh8wD6@ID&7|K#lC1p3j$WiBMiN}6c1(3}}UwN{=8Lyd)RTq*%hDort`WFQ%uHA#tCDilx9ZLCQy2`voMDr=WTQru_}jg*upB@*02L=u!RV}dZ?Ya5@rCz=PVI^OTW=|cxy5hlRje(|k6u9Wy&dy11YDZkj)uTzbg{mt=Ht~Bh?!N18Ss2ZS^)Uj2^7<mIu=ZQvRX6z^%JNyzHd8zj5_|*8++wgUanZskuo_OW;6YtOyOc6oYiNlA%Q@6H8sy|G0&|A#9nYYs{WPid>xT#ZcWF}3(&#6XZI!&dSVhZ4$)67hod27$1d%2be>+TS=)<NhVG4*PS?no^*!rWw<nyrPCjqw1WDcsDstCd~mMRc`#4h5)q<(YhYt@XuiP!YJcIs5KJ!la<M<5LHynEq`+3QDGb`@*z~5o&&bGB}1OUhn{<G;@H$?`C6SJQhFmIr^MBCu$QZ&mIu{vowknP50~!x}MDg1`~4O)Y~(Sxv6;IXDMfu^9!Ld(U>{#GYTUqDPCv*CO{CUYo}-2^Z|hC>62+Dy)ZF8m1-x`_}eFE577NmLdzY5KHivm`_QO*9;|mRIygOC;j+F1$@Da!=t{mg?q+6-!~Hb;%%L)QgvmdbTDRU`UA$AQ*MpLprRQFN30E}&rkUZv$_47!wdx#YH7XC*r$-d9<9<O8uF3<Q7>!f;<4EVnaNq9G0dHc27Dp#w42lc_&aW<>K>(rQxB(5fFyFem*uSXj5&}tDmzR+t!&Z1iVawvSewc56_&s{Al~4{8&_g>Nvfd{Q7g{;!?pX`#GgUruE@1?Ygn?8xlg1J357?F)B}x^HkCl?ySjs)kFle?UJ31oKe#Q45eh$+vt5+|3+o89n{zdpwnt`p!2I-%(@PPQJ1r?0s=%RLnD{V55N;##x^MYE>c#;x;t-MtLZWXi$@TZ(0Va_QgGYv9lPLolAF_pNFTnn7_5Q0UjT%;ht=&5!w1?z+2f(c;Hw$NXf(m8Q2*&OM}W;4OaUGP7P;6HM|;Fr7L-vanYxt1fqe|Qx5dG<c#Ad+M{dmD(;f%0Is2L2<@6|IjxZC`tT`}zO$6J{;?M_N!sKV>u#=CjUR6X~;;lqxDLA<8obZ07Kj1T77Sz*}_GBizF%ni6L?5KR+JF$I>4V4O0MU831pp1I|m0p*RSB2yZzG@b+#6paS{MaYpRwJqp>dkcaA6@kxyO0w2SGfpJo!(t-Z>>7e+%n%H@hr{+@V@m*vu+|cAoFOOt!7afCP;Y;F2Fp}VEG+ze<^L`YBEFiwYJGdVYZcm%!1CfSQd{R1*K)9&3#lgKK0SkT4OIm(6Equt>rUZqk15zjYHwy39?IHmuPNAR#93<?M#`!*4A9CkGeW2XNHfV?u++r>7QqH(h>8ZJK#cSvIjIbHmheP^kRdQjEf6mGD3hcboPQH@@_>7;We|dg=p><>!C)W-X`wN^f!rZ+XQFhNgVtnQ48!Ryi|J@zOlZIH+e=5r%*$iej=gkr>@XQKrj(tajFDm4QAT#H#j|TI2I#akqXGJ`)@TSc4AsF096n$@I}hE?43r3Gn)?r9I;I7$-N;73IOF!pH_K=#s=GVS7fZX-nW!$G8MYTb#7SoySwLF-2a8zf3)j{>SX}p9rS;|2(%AGyAj6}Y?Xfr8F+H@Yp?R43tnD>4&ji8NS|6pn!oh|oJg7jtv_fW^V$b@B;B*oq5H6hxDJEew7>y9L3If;aFsWmXL<pOCl!O?#3bX)>ZBjlHT#XY@Ud|CsNRS3jWey3@NWt``WSx>x2C5@-RLi7!gf=k5qqtp2@;<B&t~EFnLUVj#JT#_KDMEY*bF6WC3ZDV*kBy(>@8fRv<csy$6iyy%gnA&X9^RR)zl;EYQZlQl;?)!1|KTR5U%*>_Ir(BG{Z}o~r9h93Suth=O7^fCJAAbK^77abgCe#XPSx<x5i)j!?pmWAYmHFe#p>nx*57Wn{&A=M$$YJ~{LLEU^UBeqZFJ&qwtrkij13th^d`GqTTr!bE=$!o*^Uv+`jVCpT+e@i&!M5rd*L7adJY?AvysiZS+CVAf5uc+-@jR|9a!v@vaDXY)@b=G{CyO|7$aCrHo-7M2^$%=5(XL4i5~jbiw252%9waBIIj02oXQMzA_BOVof?&5S@Q=qCjVkUT5DWJ$`6f8;8bYGk`0`B?u?IwD#o1j)^nqI`LsF{uo+&%aL0MZ64R7r81)D%Jphm^>2OIW@j6N{Wt?csyyK2B6NJ@5P+}Y>jAb~ht<+E)os1@eg9)Qg#<<98;_+c+2^YcNUE}gB8JCh^4`^IActWlp>OsjCjSG}{FZ{c2;{pchi5ZuXp6|w{ptSqXrg7N`Kw4{DMz%H@7a0sq)+%m;Hi_|MJvCmyC^aaWOt6VdMU5r!gD9iCWW?AECWKNIA_D+YlOd5Dh^9tLqoq<jLw4C3i&iaI&44<fMp3XJHPM1+;TRR(;9%xSja;@#md13?9Ue1s*UCIgR;B}<wT5Q2ePNuj$2@rHT88_xDL;J=#;7|(SFIc!w4(dUiL@%|byt<^L_fROKG)5-pJRVz>C<X~9(=&`#K$%}2w7|GkWSGNLOBgG2;z+nhDjA<&kn^9B%{m*;S$d>5+bQ}(J2je%TRk<e(N}jOBt@Uj-0Bf6p2|%>%oZZk(u&Hz~p422$e+nz!*2uD#~b})Mci#6dFcSCL}L>VmLg?63kqV_w`_ZTZGDt)rt~sHxsJ0yQ7z9!mfZIA7;S9<OTy4W**$2bhZ<eB}3!#(R}AQOwl@9ZfqGCs+0!ivx|EX_waM0$0J4S&zA-^(G2VwtadJZd8YN{#laeuPg}Nsuo4tu+DDfZb(Cik046|oI{<c+#Ag?uD9fLMZoihzBb%+<ZDG({GVbsZd$1v7ky6N7F&<#tV5#)X8SwV4f`qKjIcC9<1os{Q9Wp*!4=Q<QxpOH8PP`3~Lnn0_h9*E@7o^Kc2+6^^a~N_&MhF*CdTo>ed-0^$Z0;o_FrY_w*}TKqj6`@qHgmSi=B==KqyyMz^Aq;7pMq|`md!B(e1ncON*j~&B*yFk)P291GZRTlktjiVfJ=ayk$|hKY^2@_1H4T{2$!Amj1y<2HQA%5Ouci+X2QIaMgimr&fY{}h;zYOO-weKJ1z}lXb}Qc8mR1vur_H99=Nikvln7(5}Hi2uI9%ZlQ4iQR}OTfQ;)zjH&H)+e2kfD&x$?qx`ZFNevweZ;J^bt?r$%i?KXP7+wkpAkQ2M4eT<}S-MGAZ{!DB6GNjjD{2YFw(jWHC#*BwXE{?ltklgXc_|$B34U9W^mz({IV~idz(OL<$L)h2TJNpayP%D*Mf1B^_*j|`N=B|Epvwii8&aUj$s~7u=hRQ7pf4|$lw!ySY*;s>RL(Fbm_0BGItP!q=f+E}~w^QRqP=r6-Uj6V+e=%&)`gR`KeRX@OoE^&{8RisVh3Oc;!_%4frb33xvzffsA$teYU@d@0wh#i?a~*MBJ5UPVt90H6oe2j@5Wu$5fmy|!)<XIyF^rCs8r)vaxB#L@+>Ayo@Ypz=g?1qVS``;G+T@7UUQ;3h#RaA@#w1x%Hjo@6q!R=)R2#Wf0EalWzj?ATJ)Yk!o4Z*W$Y!0^iR7X#jb(KWCG8wWlh+gYiBjMvDuJJP>6a(4(<zj}&)<2GY9+Xml<{3W?@&B%v7--yc|C)NR_(|dr4PG=^pS#jZKZn{-nR*|OY5_KY3a41{XWJ5d2hR?zDGKLn96<G)CXYn4h6<qf+ypM(l$k%z;>9JjWxnb)}P)WQ4#Q)weeJY1-`BXSW}X;G?eS?0ykM(sx!_x3lVbykq8rj))F9&+lguB-bfDQ)>0^InWD@{Z>%HKv!oTtS?ff>6v)h()!>t>$ZX6u1tqp+>p<SxX1~Mt*zC6(M`AaQ#BLmk-8d3E3oSzn_Ko7w5ETs1&U$dFIs7sGX%m}iB*7b%d{oYdY`~q)hJX(*87`i5+E|jx*qcsMs|hv65bm8J)=+`W4<drhqYoe|_$s&u8*Q_Q0q%9laj+Evz8PY0Ie&D~nWzjGE;AywCxFoORs(z-xp#n%-8d4vaU^!*NbJUu*twV)iX#*pK8mCiq{JjMKyv_c?i&H4f&f39@l0*N@DNcOBVY)?yyjNPWD?B+#2SnfG*jU;1BzQ|xntHVz*>ZK0|h(df&o(iLjy;hp*~P=k^~cgk4+u*P!b!WD?=&6?V6@c9VpHHJl9OV)|_>-<6(azjDw8!pPK2#hsC~FC%R5d9Y#2Tuo!BQlUNhp$(pA$)m#kOM@eK#;ekZ(+V1?!6NCGI9Q}7d@|pJhH|_T>g6<bgj;)=IsnE<<7rs7FF!2Yb#@1mRQ2j8IG4ppuJxHu(XLuPVco7#OVxZ9f^Fh(Nb-BGXUxjeE2~;1Vd$mTfXubC*xE&9y+l*T^*H+;TR^f{~#me_fE4OZJOm1nI&n6P3a0{i)7)FeNBiDuOx~ArQY!tLJFo9~T!4FITYtC6_lzP2sdXkJi@I%h0l>uwXJF<z9ygVkVvjY}J$Ed}PuF5m(IMKvPP94+M1(kIKC)(iZaT)=oL}|b#_o9qmZ(WX@C#`&>P6!E(xp2ltmK5%ga*iYOwPeZVY#7{cGc(x{#^im)@7!vuYvM9ZG}NeJye5cKH3#;tmPE8c1(u98yX4*J<SlWq8F@MT0~fpG-Na`e<&bSe%F@W~Eb=~f1`Iu}9MvSH&+7%zj2I}0GvNNJKtdG8DZ#bNQejmLkr|&=Mk*y#09@N-0mZ;yi{$k>y6ke&QF|dgNg5*~li+R2)+uVe&z=zQr=6x=$fS&70b}G)mb253g1pRVVrZ@@CwxtSRRDX(MJ;<p!7a~BJ>alom%L9AdCTs*8F_{MgQUCUeLUoSP#^k{lJ{{lU?_B@HIBrjITKhA;e`pA<unkrm=l(Sv7B%jFanH^xZVz2*38izCR#J*z>5u*Ywkcuf+-~pq@$R`2xXd*WFQMci4q#Ho4}j(T0$}coZ4up^E?{xb&Unnlaz%<k-=yO6s9pg0`fw30gB*iKKTIl4nC~std=P!!r2rOXvHphcOH4$pWJPqTQ2y<%&nqu;n@xLI?`>~OW%24#igYVC`T>t=q#GX*LihTF=N26{zPuMj->VF#m;*vI>hV%xYJT)`sI?2qW$r56)x=k?L%-P3C5}Lhxy>B_cHk;vT%dQ?6$dl<gk3~-F9eA#;C?9!#O6vW0Fi5T+u8u_la5+1H}as6uL^*LTct^<RWOoX$sNO3>O$_6GvG3s1%I$qYg9)CNzooP7rB0l}x4J!F=I~1pcq22ApPGCqgX-{Pn?jzrC=u_$DQ5y|Umq*D}z$CZN@7CK_I2Sy0P8P&@KnSngn0%8{^?W9!z(u^QvMuw1_aVw5vA1j|P{rhhWsb_kXlNF@PyhI8By?IO3yivAL0<+KXGajT{A(g#{@^oSmskSQyPl`O)z-y|<XA})s@Gp=vY7HBUM21R$=aqpsI%v-oF8)b}>_+&GKrx`?aRCpSV=1Qw%D6ls$o<qtCtcbba08x!o&_&9}jQHlc=w@BHBd1Qa)Z7SS?1|~HyBuLBW3j#X`O3H76)zo!@lLUN{tOPA@ojg11t=|zib_kZmAx3BS`J60CD894Vy{P89^CSV(aHNEVS6OS_s{i8TLy0`3taN<tH0xBy7j^TdX-zb_2cTNmvME)r)P@x{FV0A^1W)GT*7IBZjh#L%SnUoD&*T`%#6R>-Y#%P;f)1<NsHvmm!H`jyy$J{*hDJ5f{z;Xr<9qaN;48Q(+nIm8xzLc+bHc`?Ryg6JYiuOJ}(cRQK5`hjzEzWOZP~4O`#uj%it3x(a;>iDCr^TQ|bL`p0i*;<p7ihhZTeS!LgX6pgt>ncM&DlQ<fq=1fvX0r@&QczI<*biOQViAgvD0c&eha8C-DOP~wT8q1=6)z?OKPv^PqDM5MMsC1SUk^pvPw(m$J|ALyQ2g}oYnZv~|Q^v4MMUYWPX`wDGO4E7@(!_8rTZy^6GlKxSXXvn7@)xt=6jng5P%A^v<iD4t12X0GaLo!K7L$croqxMm-1XPI}9VdZP!h!l;0{QSwMiTsYO>MQL*>M{~HWX|@0^~;;!I?KwD+R-b#JN^f3Z<-bL_wb0MtWl;p+fUr(mzY2U*GSyhIwK)+$KmLE#`Zr-I`Co0ecYhJ%~ONn17Umg{PDBkA*~QNk6h7%IAWT^JF*xSTU+NF8VgeXib&PQaVE-wL~)FsPqBQog}k96Ja$CNe3XG$S!0Wg5i_}jB96<ND91u<D8TUCw)Rtk;f3S3M^>FgyJeY#)I=tZ5!#8AY3y}c1izilK#GZdSdlPu$PY!_FMAlhmF}T>>umQ(Dsx5v5;u!9d*J*XC<Ra;qylAWp*y8(D&(8VqR;mLiB<Q9<m3Q+<IZCPcDG#E)2*!WCn%;C)}fTL3^crX86`RjBzSyz&N-Vb;K)Th-TpS6UU{pG<jt$NfHbJSQy;Ol3n(OaRu&t&@8yPZKMYS!tnK~yQF`1NH04*ve;Yx8vVx6HI!F&-88)h&_DE(O{ij3l<te&ItA>)cYa@W{s^A$fVoGk{#ExK6>sZ-JhrgkglQ8orX~xPb0Mi9Ua7Q^CoBgFU&-LebB_j(kEQz#Z3-FH4&|Qg$P|+%gSQ+#H<5eCyvv-)sEJL&k_cb}*B46eoDUpbVJbBRi>BZ-Mp9DJGQmBy_%Krg_JkrTIVW%_odfg=YLhcjXb}j$*fZlxLN(7!lI-j@<8k*f=Cg&zje6%+{b2cM33;ST$PMtfZvdiQ?{$cyPn3`&9j9SJt}{`O4v&xZ*`Em!G~H^TGLaZ3!UD4B;F35P7@$8VW1=a0z*u5YI|mGnQVU@f_XOv%Y0kkVYnYEoW$Cg8$1^AN9)Z5ZMiRIH5KDqiqZZtFMV0bKdln+Ni{Oev_Bj&=Sx}l>R@Nk)do#i~K)Sx%K6ev?Z?!L6=~Z;##jaJ~Ykl>{pT2K>{LRXp4{$72Db%1g&2RFu)qBaXBf_Se3@7KNN+Hfom$3suUUg^=LL`4=vcod&;`cG&clG>y``mK-hr8_$7eNx`h=29sWrW|ymr5`VNUQaaJC!nR5J0q8U0hf_zf`mqFI5qaF{$>g+ue7|e{mb>h;b^e-$t>ITHy8&`$^6LyylD6S2tSMuXHCX`YnZfLq1tvxwVYz@US~U1!=jv1eftGwdcQq_E_Hx)jGXum0|1BjcyOzsO>t9(GOw=ofwAVYu=B%uV{nHqjjhPci<bxx}CY4JuhRimfKX|?B{1X`B!!81m-KJ4l2=XZe#A3+Z*)xQ#1AEobN5#!ydTbHK*@Cs$3<QL7c7JI@3P?!I~cbn|*-4IC}_#4gU2a)N`Tr?d^kgIC3z?ZW?Ij2b2<i;z~;-QjN%3x!My%3wOm5AzMfeLHWZXv|IVEw~Z9O%(RMw2vF`ETV0rkR<1JYmV9+_zJ2v(0YnA`#O0!$yes8-_^RA@`rB5wcnEtf>fyrst#h|AZ*Ya+K)-nLP)EL1p+L)vz3ng0wy*uUT7<bU-@35)TtCtF@*SL7M33XWiwBDPGCPoA_x5gPo2Iad5|?GbTgLd|G4?Y29l8;YRGGsU$Pzx+7T_NDo|=IV$QbXgvW9Q{%+WiUbW?K~y5b!4l3M5P8t=O#9Amqr#FZx^TA~~`B3VKmi$un#lh2%R7|D?owTg-oC0$@qT9Q0IVcz4tSAsJb6r#tI6h<uoC(vu=yrn4_bUlcJ+buXd@Wp#6X#%^%%W-5U_U+8<c$ny0;+e+jB7i?P(RjNyKAR??_oI7PYbG}nPQnG#ZejxM-{ihRo}L{m8dGrnM1TYE|BP=;x!JU@n49WQt?1MpxSl3YH2{!H?S&r)dO{DzdwVHAhh{8}zf*qnN`~u==bC-uY`KeJLMQp5zW=;6&k=GuzQwv$n8Q4p({8F);%-pp+NtrWSl~ykbgK@P<-$t`xjmDn8#A*t@C;7%;hj^8=wp;6`Z;JH-1P2?_)aRr#*Q5AzU*C;5%)Xwda+mRF?RHMEI5<TH>RHN6#e;L(ed=$RCz1r`r-rkm@43Gx4(kbYkhfk_3X_8L#uvK+Q1UeZmmEuhBe;#XkFq`{PlI(G?SWh6SK9-SfW-v-CnaBYPH8?+y^C6xn7m3SB=_XN9E7&WR5(nDSbK!)0Y=UZ7bi*veOVV(y%@pWp>98j|q#9Z(#9sLvd)?qRJUx^TlzgxWKJM;O~VHdmf=H1CEfGlG9!qiVtEb&$z6`Mx_a{2HZNMv%$C|B4zFa9OpI}$#fzZQqM>e1il*#oJE5{vL(^Db5m(UWeUtwrZN|SI0OEoFkE9;be4oNj(W9zk_vhQ=n|?FRCb*`?kpYX+u}6}i+VR4L9#2&PB+BMp)39ctzG;29Wd^<E@F>{jt5tCqt`<h><&=ME;`WBsy;N>iOUYqy0qANeQPhoJ)B&*b@2hG%y8OsGR1MX|8x`tlxEzO6Q7j_(5yGX!ZquR;?_5T``$RlYb3<fe|4+|2I{ppkJnxS6>_zI`^6hIXv*5_Fa2k&n#pDl720=qs_kib1w^H_?S<>@^Jj;(uo#fkkl*mMPPGkn|Nc0<G`fS8EsfGZ5AHtWSl?wA%eO<UF5GTi_@Okg)f<rqZ!TK@oCiaWmF;ZG{pjx6_ab*P$Av{5%Ud>RIa~7G5;ntt^HwHb+R*_{b$D=Vah(zEd3WWe;D?-VE1#3}P=SUAI^8Ug;=cQN36QQJI`k|95%(rywm!{Pr3HG?$9jJd-5En~X@aen&>CgvdLNx}*&~}`dw^=(Z_3+QuSYPwhIb6vqrt?64sJ3b_vnq<rZah)c8}h~U9&ex7%CzhfkO6XBbqo~z=Fd6jN%6r7XBmny<1@TdLKnzoBd$M)##)uDty~uqOZKV=h0>G=3Ev^5ET+L+LP=|V9CKRg^rvj!l|f)BR+`47&S>~Lb=Eu96<EwQWQcO0cSLLfe~XYYXJr{Dh%q$g263}DM+bYh(QI*VW4S5;5=GO<O9y}osQTKCSfEnUYl#CqT|IDd;Q$RsbXUMzvsr|b47I(RvA7D_-y^@a_i1zjO2CsGQMqS^+NexHgx5#oh@3+H`=$pZZCa~<0%;9tm$K;N9tSe@tcptM>^oWJYFm7{3g`-c(=|+u+Fbmb$;9vePyB647|%D&-aS?e5aVtV+3(1=<`)U$CzC^=6+KBX`5yS{{_Y&+cY5Gp+l8XL;3A<rq)RPr|&z{2_Q;Poo$=gd}`sj4NlEdfY)uE<$MHu9pNx+D-3r>W!nqQ$30woN{Ltcw9w7cZwG=T#o!s?RQc=_zRx3)h+$B(OfK@Qt-*~kUO68fi^f=RWvy~nYo$EF)x{<z>4MBa1tl%#%3^e6?=-&eiOPhVYi!Vl1V<g`foH?OZ+0}rXoV!D9}DB}W&+flY)qyOZfnjlNYDzQv)cb(O~`7atCaBCdX`-z39o`m{{Hv>AM`#^#Q'
DATA = json.loads(zlib.decompress(base64.b85decode(DATA_B85)))

def digest(b):
    return sha256(b).hexdigest()

def read(p):
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f"Not a regular file: {p.name}")
    return p.read_bytes()

def transform(b, ops, name):
    for source, target in ops:
        a=source.encode()
        if b.count(a)!=1:
            raise ValueError(f"Unexpected content: {name}")
        b=b.replace(a,target.encode(),1)
    return b

def stage(p, data, mode):
    fd, name = tempfile.mkstemp(prefix=".msds-audit-", dir=p.parent)
    q=Path(name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(),mode)
            os.fsync(f.fileno())
        return q
    except BaseException:
        q.unlink(missing_ok=True)
        raise

def run(root, apply):
    for part in ("products","assets"):
        p=root/part
        if p.is_symlink() or not p.is_dir():
            raise ValueError(f"Missing regular site directory: {part}")
    oldpath,oldhash,newpath,newhash,ops=DATA["asset"]
    oldasset=root/oldpath; newasset=root/newpath
    # The original immutable asset is retained. Only the newly generated asset gets linked from home.
    old=read(oldasset)
    if digest(old)!=oldhash:
        raise ValueError("Unexpected search asset baseline")
    new=transform(old,ops,oldpath)
    if digest(new)!=newhash:
        raise ValueError("Search asset readback mismatch")
    asset_exists=os.path.lexists(newasset)
    if asset_exists and read(newasset)!=new:
        raise ValueError("Conflicting new search asset")
    changes={}
    for path,(before,after,op) in DATA["files"].items():
        p=root/path
        b=read(p)
        if digest(b)==after:
            continue
        if digest(b)!=before:
            raise ValueError(f"Unexpected site baseline: {path}")
        v=transform(b,op,path)
        if digest(v)!=after:
            raise ValueError(f"Output mismatch: {path}")
        changes[p]=(b,v,stat.S_IMODE(p.stat().st_mode))
    ndetail=sum(p.parent.name=="products" for p in changes)
    if not changes and asset_exists:
        print("ALREADY APPLIED: all detail, archive and search changes present.")
        return
    if not apply:
        print(f"DRY RUN: {ndetail} detail pages, {len(changes)} existing files; no files changed.")
        return
    backup=Path(tempfile.mkdtemp(prefix="msdsmoa-audit-fixes-backup-"))
    temps={}
    swapped=[]
    linked=False
    try:
        for p,(old,dest,mode) in changes.items():
            b=backup/p.relative_to(root)
            b.parent.mkdir(parents=True,exist_ok=True)
            b.write_bytes(old)
            temps[p]=stage(p,dest,mode)
        if not asset_exists:
            temps[newasset]=stage(newasset,new,stat.S_IMODE(oldasset.stat().st_mode))
        for p,(old,_,_) in changes.items():
            if read(p)!=old:
                raise ValueError(f"Concurrent change: {p.name}")
        if not asset_exists:
            os.link(temps[newasset],newasset)
            linked=True
        if read(newasset)!=new:
            raise ValueError("Search asset not readable")
        for p in sorted(changes,key=lambda p:p.name=="index.html"):
            os.replace(temps[p],p)
            swapped.append(p)
        for p,(_,v,_) in changes.items():
            if read(p)!=v:
                raise ValueError(f"Readback mismatch: {p.name}")
    except BaseException:
        for p in reversed(swapped):
            old,_,mode=changes[p]
            os.replace(stage(p,old,mode),p)
        if linked:
            newasset.unlink(missing_ok=True)
        raise
    finally:
        for t in temps.values():
            t.unlink(missing_ok=True)
    print(f"Backup: {backup}")
    print(f"APPLIED: {ndetail} detail pages updated; checked both download paths; sitemap unchanged.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    try:
        fd=os.open(a.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX)
            run(a.root,a.apply)
        finally:
            os.close(fd)
    except (OSError,ValueError) as e:
        p.exit(1,f"NOT APPLIED: {e}\n")

if __name__=="__main__":
    main()
