import os

mock_dir = "resources/mock_responses"
os.makedirs(mock_dir, exist_ok=True)

tmpl = r"""\documentclass[tikz,border=12pt]{standalone}
\usepackage{tikz}
\usepackage{amsmath}
\usetikzlibrary{arrows.meta}
\begin{document}
\begin{tikzpicture}[scale=0.5, >=Stealth]
  \draw[->, thick, gray] (-5,0) -- (6,0) node[right] {$x$};
  \draw[->, thick, gray] (0,-5) -- (0,6) node[above] {$y$};
  \node[below left] at (0,0) {O};
  {functions}
\end{tikzpicture}
\end{document}"""

figs = {
    "図版13.tex": "",
    "図版_正解_11-1.tex": r"\draw[thick, blue, domain=-1:4] plot (\x, {-2*\x + 3}) node[right] {$y=-2x+3$};",
    "図版14.tex": "",
    "図版_正解_11-2.tex": r"\draw[thick, blue, domain=-4:6] plot (\x, {0.5*\x - 2}) node[right] {$y=\frac{1}{2}x-2$};",
    "図版15.tex": "",
    "図版_正解_11-3.tex": r"\draw[thick, blue, domain=-5:5] plot (\x, {0.8*\x + 2}) node[right] {$y=\frac{4}{5}x+2$};",
    "図版16.tex": "",
    "図版_正解_11-4.tex": r"\draw[thick, blue, domain=-6:4] plot (\x, {-0.666*\x - 2}) node[right] {$y=-\frac{2}{3}x-2$};",
    "図版17.tex": r"""\draw[thick, blue, domain=-4:4] plot (\x, {1*\x + 1});
\draw[thick, red, domain=-4:4] plot (\x, {-0.5*\x});
\draw[thick, green, domain=-4:4] plot (\x, {-2});""",
    "図版18.tex": r"""\draw[thick, blue, domain=-1:4] plot (\x, {-2*\x + 4});
\draw[thick, red, domain=-2:5] plot (\x, {\x - 2});""",
    "図版19.tex": r"""\draw[thick, blue, domain=0:8] plot (\x, {-1.5*\x + 12});
\draw[thick, red, domain=-3:4] plot (\x, {2*\x + 6});""",
    "図版20.tex": r"""\draw[thick, blue, domain=0:5] plot (\x, {-2*\x + 10});
\draw[thick, red, domain=-1:5] plot (\x, {\x + 1});""",
    "図版21.tex": r"\draw[thick, magenta] (0,0) -- (4,4) -- (8,0) -- cycle;"
}

for name, funcs in figs.items():
    content = tmpl.replace("{functions}", funcs)
    with open(os.path.join(mock_dir, name), "w") as f:
        f.write(content)
        
print("Generated mock tex files!")
