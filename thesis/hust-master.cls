\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{hust-master}[2026/12/26 Unofficial HUST masters thesis]
\newif\ifHUSTenglish
\newif\ifHUSTduplex
\DeclareOption{en}{\HUSTenglishtrue}
\DeclareOption{vi}{\HUSTenglishfalse}
\DeclareOption{twoside}{\HUSTduplextrue}
\DeclareOption{oneside}{\HUSTduplexfalse}
\ProcessOptions\relax
\ifHUSTduplex
  \LoadClass[12pt,a4paper,twoside,openany]{report}
\else
  \LoadClass[12pt,a4paper,oneside]{report}
\fi
\RequirePackage{iftex}
\ifXeTeX\else\ClassError{hust-master}{Use XeLaTeX}{Select XeLaTeX as the compiler.}\fi
\RequirePackage[fontsize=13pt]{scrextend}
\RequirePackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\IfFontExistsTF{TeX Gyre Termes}{\setmainfont{TeX Gyre Termes}}{\setmainfont{Liberation Serif}}}
\RequirePackage{geometry}
\ifHUSTduplex
  \geometry{a4paper,inner=35mm,outer=25mm,top=20mm,bottom=20mm}
\else
  \geometry{a4paper,left=35mm,right=25mm,top=20mm,bottom=20mm}
\fi
\RequirePackage{setspace}
\setstretch{1.15} % approximate Word Normal style; confirm with original DOCX
\setlength{\parindent}{1cm}
\setlength{\parskip}{0pt}
\RequirePackage{titlesec}
\RequirePackage{tocloft}
\RequirePackage{fancyhdr}
\RequirePackage{graphicx}
\graphicspath{{figures/}}
\RequirePackage{amsmath,amssymb}
\RequirePackage{booktabs,tabularx,array}
\RequirePackage{caption}
\RequirePackage{pdfpages}
\RequirePackage{cite}
\RequirePackage[unicode,hidelinks]{hyperref}
\newcommand{\HUSTtext}[2]{\ifHUSTenglish #1\else #2\fi}
\renewcommand{\chaptername}{\HUSTtext{CHAPTER}{CHƯƠNG}}
\renewcommand{\appendixname}{\HUSTtext{APPENDIX}{PHỤ LỤC}}
\renewcommand{\contentsname}{\HUSTtext{TABLE OF CONTENTS}{MỤC LỤC}}
\renewcommand{\listfigurename}{\HUSTtext{LIST OF FIGURES}{DANH MỤC HÌNH VẼ}}
\renewcommand{\listtablename}{\HUSTtext{LIST OF TABLES}{DANH MỤC BẢNG BIỂU}}
\renewcommand{\figurename}{\HUSTtext{Figure}{Hình}}
\renewcommand{\tablename}{\HUSTtext{Table}{Bảng}}
\renewcommand{\bibname}{\HUSTtext{REFERENCES}{TÀI LIỆU THAM KHẢO}}
\setcounter{secnumdepth}{2}
\setcounter{tocdepth}{2}
\titleformat{\chapter}[block]{\centering\normalfont\normalsize\bfseries}{\chaptername~\thechapter.}{0.5em}{\MakeUppercase}
\titleformat{name=\chapter,numberless}[block]{\centering\normalfont\normalsize\bfseries}{}{0pt}{\MakeUppercase}
\titlespacing*{\chapter}{0pt}{0pt}{1em}
\titleformat{\section}{\normalfont\normalsize\bfseries}{\thesection}{1em}{}
\titleformat{\subsection}{\normalfont\normalsize\bfseries}{\thesubsection}{1em}{}
\titlespacing*{\section}{0pt}{0.9em}{0.35em}
\titlespacing*{\subsection}{1cm}{0.6em}{0.25em}
\captionsetup{font={small,it},labelfont=normalfont,labelsep=space,justification=centering}
\captionsetup[figure]{position=bottom}
\captionsetup[table]{position=top}
\renewcommand{\cfttoctitlefont}{\hfill\normalfont\bfseries\normalsize}
\renewcommand{\cftaftertoctitle}{\hfill}
\renewcommand{\cftloftitlefont}{\hfill\normalfont\bfseries\normalsize}
\renewcommand{\cftafterloftitle}{\hfill}
\renewcommand{\cftlottitlefont}{\hfill\normalfont\bfseries\normalsize}
\renewcommand{\cftafterlottitle}{\hfill}
\setlength{\cftbeforetoctitleskip}{0pt}
\setlength{\cftbeforeloftitleskip}{0pt}
\setlength{\cftbeforelottitleskip}{0pt}
\renewcommand{\cftchappresnum}{\chaptername~}
\renewcommand{\cftchapaftersnum}{.}
\setlength{\cftchapnumwidth}{3.2cm}
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
\renewcommand{\cftfigpresnum}{\figurename~}
\renewcommand{\cfttabpresnum}{\tablename~}
\setlength{\cftfignumwidth}{2.7cm}
\setlength{\cfttabnumwidth}{2.7cm}
\setlength{\cftfigindent}{0pt}
\setlength{\cfttabindent}{0pt}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[R]{\thepage}\renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0pt}}
\pagestyle{plain}
\setlength{\footskip}{12mm}
\newcommand{\HUSTfrontheading}[1]{\begin{center}\bfseries #1\end{center}}
\newcommand{\HUSTfooter}{\noindent\rule{\textwidth}{0.4pt}\par\noindent{\small ĐT.QT12.BM.01\hfill Ban hành lần: 02\hfill Ngày ban hành: 28/04/2023}\par}
\newcommand{\HUSTformfooter}{\vfill\HUSTfooter}
\newcommand{\HUSTcover}[1]{%
  \clearpage\thispagestyle{empty}\begingroup\setstretch{1.0}\setlength{\parindent}{0pt}
  \begin{center}
    {\fontsize{16}{19}\selectfont\bfseries ĐẠI HỌC BÁCH KHOA HÀ NỘI\par}
    \vspace{4.6cm}
    {\fontsize{24}{29}\selectfont\bfseries LUẬN VĂN THẠC SĨ\par}
    \vspace{0.75cm}
    {\fontsize{20}{24}\selectfont\bfseries\ThesisTitle\par}
    \vspace{0.65cm}
    {\fontsize{15}{18}\selectfont\bfseries\MakeUppercase{\StudentName}\par}
    \vspace{0.15cm}\StudentEmail\par
    \vspace{0.35cm}{\bfseries Ngành \MajorVI\par}
  \end{center}
  \vspace{1.25cm}
  \noindent\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash\bfseries}p{4.8cm}X>{\raggedleft\arraybackslash}p{2.6cm}@{}}
  Giảng viên hướng dẫn: & \AdvisorOne & \ifnum#1=1\rule{2.6cm}{0.4pt}\fi\\[0.35cm]
  & \AdvisorTwo & \ifnum#1=1\rule{2.6cm}{0.4pt}\fi\\[0.35cm]
  & & \ifnum#1=1{\footnotesize Chữ ký GVHD}\fi\\[0.15cm]
  Trường/Viện/Khoa: & \multicolumn{2}{p{9.6cm}@{}}{\SchoolVI}
  \end{tabularx}
  \vfill\begin{center}\bfseries HÀ NỘI, \DefenseMonth/\DefenseYear\end{center}
  \vspace{0.3cm}\HUSTfooter\endgroup\clearpage
}
\endinput
