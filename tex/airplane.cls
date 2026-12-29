%% 飞行模式的 tex 版式。复盘、题解这类成果都用它，写法见 playbook/report.md。
%% 用 XeLaTeX 编译。平时不用自己敲命令：python3 tools/web.py pdf 会找到它。
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{airplane}[2026/12/29 Airplane Mode]
\LoadClass[UTF8,a4paper,zihao=5,fontset=none,linespread=1.16]{ctexart}

\RequirePackage[left=21mm,right=21mm,top=23mm,bottom=22mm,headheight=14pt]{geometry}
\RequirePackage{amsmath,amssymb}
\RequirePackage{array,booktabs,longtable,tabularx,xltabular}
\RequirePackage{etoolbox,enumitem,graphicx,xcolor,fancyhdr,needspace,float,caption}
\RequirePackage{listings,fancyvrb}
\RequirePackage[breakall,fit]{truncate}
\RequirePackage[most]{tcolorbox}
\RequirePackage{newunicodechar}
\RequirePackage[colorlinks=true,bookmarksdepth=3]{hyperref}

%% ---- 字体：有 Noto 用 Noto，没有就用 TeX Live 自带的 Fandol ----
\IfFontExistsTF{Noto Serif CJK SC}{%
  \setCJKmainfont{Noto Serif CJK SC}[BoldFont=Noto Sans CJK SC Bold,
    ItalicFont=Noto Serif CJK SC,ItalicFeatures={FakeSlant=0.18}]
  \setCJKsansfont{Noto Sans CJK SC}[BoldFont=Noto Sans CJK SC Bold]
  \setCJKmonofont{Noto Sans Mono CJK SC}
}{%
  \setCJKmainfont{FandolSong-Regular.otf}[BoldFont=FandolHei-Bold.otf,ItalicFont=FandolKai-Regular.otf]
  \setCJKsansfont{FandolHei-Regular.otf}[BoldFont=FandolHei-Bold.otf]
  \setCJKmonofont{FandolFang-Regular.otf}
}
\IfFontExistsTF{JetBrains Mono}{%
  \setmonofont{JetBrains Mono}[Scale=0.86,RawFeature={-calt,-liga}]}{}
%% 箭头、数学符号、圆点、带圈数字、叉号这些符号西文字体里常常没有。
%% 都交给中文字体排，中文字体里也没有的再换 DejaVu。
\xeCJKDeclareCharClass{CJK}{"2190 -> "21FF, "2200 -> "22FF, "2460 -> "24FF, "25A0 -> "25FF, "2600 -> "27BF}
%% 间隔号按西文的排：标题里写“12-27 · 比赛名”，两边留的空格才对称
\xeCJKDeclareCharClass{Default}{"B7}
\IfFontExistsTF{DejaVu Sans}{%
  \xeCJKsetup{AutoFallBack=true}
  \setCJKfallbackfamilyfont{\CJKrmdefault}{DejaVu Sans}[BoldFont=DejaVu Sans Bold]
  \setCJKfallbackfamilyfont{\CJKsfdefault}{DejaVu Sans}[BoldFont=DejaVu Sans Bold]
  \setCJKfallbackfamilyfont{\CJKttdefault}{DejaVu Sans Mono}
}{}
\tracinglostchars=2

%% ---- 颜色：和网页用同一组 ----
\definecolor{ink}{HTML}{191919}
\definecolor{muted}{HTML}{666666}
\definecolor{hair}{HTML}{D9D9D9}
\definecolor{acc}{HTML}{1757AC}
\definecolor{edge}{HTML}{257DE0}
\definecolor{plane}{HTML}{F6F7F9}
\definecolor{wash}{HTML}{EEF5FD}
\definecolor{good}{HTML}{0AAC23}
\definecolor{goodtext}{HTML}{006C10}
\definecolor{goodwash}{HTML}{EDF8EF}
\definecolor{crit}{HTML}{DC3C3D}
\definecolor{crittext}{HTML}{B02A2B}
\definecolor{critwash}{HTML}{FDF0F0}
\definecolor{warn}{HTML}{FBB315}
\definecolor{warntext}{HTML}{7A5200}
\definecolor{warnwash}{HTML}{FFF7E3}
\color{ink}
\hypersetup{urlcolor=acc,linkcolor=acc,pdfauthor={Airplane Mode}}

%% ---- 标题：不自动编号，要编号就自己写在标题里，网页和 PDF 才一样 ----
\setcounter{secnumdepth}{0}
\ctexset{
  section={format=\Large\bfseries\sffamily\color{acc}\raggedright,
    beforeskip=2.6ex plus .6ex minus .2ex,afterskip=1.1ex plus .2ex},
  subsection={format=\large\bfseries\sffamily\raggedright,
    beforeskip=2.1ex plus .4ex minus .2ex,afterskip=.8ex plus .1ex},
  subsubsection={format=\normalsize\bfseries\sffamily\raggedright,
    beforeskip=1.6ex plus .3ex minus .1ex,afterskip=.5ex}
}
\newcommand{\subtitle}[1]{\gdef\air@subtitle{#1}}
\let\air@subtitle\@empty
\renewcommand{\maketitle}{%
  \thispagestyle{plain}%
  \begingroup\raggedright
  {\sffamily\bfseries\LARGE\color{acc}\@title\par}%
  \ifx\air@subtitle\@empty\else
    \vspace{.3em}{\sffamily\small\color{muted}\air@subtitle\par}%
  \fi
  \endgroup\vspace{.5em}}
\AtBeginDocument{\hypersetup{pdftitle={\@title}}}

%% ---- 版心、页眉页脚、段落 ----
\setlength{\parindent}{0pt}
\setlength{\parskip}{.5em plus .1em minus .05em}
\raggedbottom
%% 一行里有不能拆的长代码时，宁可把这一段的字距拉松，也不让它伸出版心
\emergencystretch=10em
%% 直接写出来的网址用正文的字体，在斜线和点后面可以换行
\urlstyle{same}
%% 西文字体里没有的几个符号：角分符号借公式里的撇
\newunicodechar{′}{\ensuremath{{}'}}
\newunicodechar{″}{\ensuremath{{}''}}
\clubpenalty=10000 \widowpenalty=10000 \@clubpenalty=\clubpenalty
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{.3pt}
\renewcommand{\sectionmark}[1]{\markboth{#1}{}}
%% 页眉左边是这一节的名字，右边是标题。太长就截断，两边不会撞在一起
\renewcommand{\TruncateMarker}{…}
\fancyhead[L]{\small\sffamily\color{muted}\truncate{.4\linewidth}{\leftmark}}
\fancyhead[R]{\small\sffamily\color{muted}\truncate{.56\linewidth}{飞行模式\enspace·\enspace\@title}}
\fancyfoot[C]{\small\sffamily\color{muted}\thepage}
\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}%
  \fancyfoot[C]{\small\sffamily\color{muted}\thepage}}
\setlist{leftmargin=1.7em,topsep=2pt,partopsep=0pt,itemsep=2pt,parsep=2pt}
%% 各项之间不空行的列表，网页上排得紧一些；PDF 里行距本来就紧，这个命令只是留给网页认的记号
\providecommand{\tightlist}{}

%% ---- 表格：l c r 按内容定宽；Y 平分剩下的宽度（W 一样，只是居中），Z{1.4} 多占一些
%% （几个 Z 的数加起来等于它们的个数）；L{宽} C{宽} R{宽} 定宽并折行 ----
\renewcommand{\arraystretch}{1.28}
\setlength{\tabcolsep}{5pt}
\setlength{\LTpre}{.7em}
\setlength{\LTpost}{.7em}
\setlength{\LTleft}{0pt}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\newcolumntype{W}{>{\centering\arraybackslash}X}
\newcolumntype{Z}[1]{>{\hsize=#1\hsize\linewidth=\hsize\raggedright\arraybackslash}X}
\newcolumntype{L}[1]{>{\raggedright\arraybackslash}p{#1}}
\newcolumntype{C}[1]{>{\centering\arraybackslash}p{#1}}
\newcolumntype{R}[1]{>{\raggedleft\arraybackslash}p{#1}}
%% 表格跟着它上面那一句话走，不让“下表是……”留在上一页的页底
\newcommand*{\air@table}{\ifvmode\nobreak\fi\small}
\AtBeginEnvironment{tabular}{\air@table}
\AtBeginEnvironment{tabularx}{\air@table}
\AtBeginEnvironment{longtable}{\air@table}
\AtBeginEnvironment{xltabular}{\air@table}

%% ---- 图：不浮动，放在写它的地方；比版心宽就缩到版心 ----
\floatplacement{figure}{H}
\captionsetup{labelformat=empty,font={small,color=muted},justification=raggedright,
  singlelinecheck=false,skip=4pt}
\newcommand*{\air@maxwidth}{\ifdim\Gin@nat@width>\linewidth\linewidth\else\Gin@nat@width\fi}
\setkeys{Gin}{width=\air@maxwidth,keepaspectratio}

%% ---- 框 ----
\tcbset{air/.style={enhanced,breakable,parbox=false,frame hidden,boxrule=0pt,arc=0pt,outer arc=0pt,
  left=10pt,right=9pt,top=6pt,bottom=6pt,before skip=8pt,after skip=8pt,colback=plane,
  before upper={\setlength{\parskip}{.45em}}}}
%% 框里开头是单独一段的加粗标题时，把它和下面的内容留在同一页，不让标题独自落在页底
\newcommand{\air@lead}{\@ifnextchar\textbf{\air@lead@}{}}
\def\air@lead@\textbf#1{\textbf{#1}\@ifnextchar\par{\par\nobreak\@afterheading}{}}
%% key：这一节最要紧的话。网页上是带竖线的引用块
\newtcolorbox{air@key}{air,borderline west={2.5pt}{0pt}{edge}}
\newenvironment{key}{\begin{air@key}\air@lead}{\end{air@key}}
%% 五种提示框，和 GitHub 的 NOTE、TIP、IMPORTANT、WARNING、CAUTION 一一对应。
%% 第一句是加粗的话时它就是标题，否则自动加一个小标题。
\newcommand{\air@alert}[4]{% 环境名、竖线颜色、底色、小标题
  \newtcolorbox{air@#1}{air,borderline west={2.5pt}{0pt}{#2},colback=#3}%
  \newenvironment{#1}{\begin{air@#1}\@ifnextchar\textbf{\air@lead}{%
    {\sffamily\bfseries\footnotesize\color{#4}\csname air@label@#1\endcsname\par}%
    \nobreak\vspace{-.2em}\@afterheading}}%
    {\end{air@#1}}}
\@namedef{air@label@note}{说明}
\@namedef{air@label@tip}{做法}
\@namedef{air@label@important}{要点}
\@namedef{air@label@warning}{注意}
\@namedef{air@label@caution}{警示}
\air@alert{note}{muted}{plane}{muted}
\air@alert{tip}{good}{goodwash}{goodtext}
\air@alert{important}{edge}{wash}{acc}
\air@alert{warning}{warn}{warnwash}{warntext}
\air@alert{caution}{crit}{critwash}{crittext}
%% hint：分层提示。网页上折叠着，点开才看得到；PDF 里全部展开
\newtcolorbox{hint}[1]{enhanced,breakable,parbox=false,colback=white,colframe=hair,boxrule=.5pt,
  arc=3pt,left=9pt,right=9pt,top=5pt,bottom=6pt,before skip=7pt,after skip=7pt,
  title={#1},fonttitle=\bfseries\sffamily\small,coltitle=ink,colbacktitle=plane,
  titlerule=.5pt,toptitle=3pt,bottomtitle=3pt,before upper={\setlength{\parskip}{.45em}}}
%% aside：小一号的说明
\newenvironment{aside}{\par\begingroup\small\color{muted}}{\par\endgroup}

%% ---- 代码：有语言的用 lstlisting，原样的数据和输出用 Verbatim ----
\lstset{basicstyle=\ttfamily\small,columns=fullflexible,keepspaces=true,breaklines=true,
  tabsize=4,showstringspaces=false,upquote=true,
  frame=single,rulecolor=\color{hair},backgroundcolor=\color{plane},framesep=5pt,framerule=.4pt,
  xleftmargin=6pt,xrightmargin=6pt,aboveskip=8pt,belowskip=8pt,
  keywordstyle=\color{acc},commentstyle=\color{muted},stringstyle=\color{goodtext}}
\fvset{fontsize=\small,baselinestretch=1.0}
\BeforeBeginEnvironment{Verbatim}{\begin{tcolorbox}[enhanced,breakable,colback=plane,colframe=hair,
  boxrule=.4pt,arc=0pt,left=5pt,right=5pt,top=2pt,bottom=2pt,before skip=8pt,after skip=8pt]}
\AfterEndEnvironment{Verbatim}{\end{tcolorbox}}
