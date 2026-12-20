#!/bin/bash
set -e
source tools/env.sh
mkdir -p refs/type
ref-web auto 'https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/ebgaramond/OFL.txt' refs/type/garamond.txt
ref-web auto 'https://cdn.jsdelivr.net/gh/notofonts/noto-cjk@main/Serif/LICENSE' refs/type/noto.txt
ref-web auto 'https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf' refs/type/EB-regular.ttf
ref-web auto 'https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@300&text=%E6%8C%AA%E5%A8%81%E5%8D%B0%E8%B1%A1' refs/type/css
url="$(sed -n -e 's|  src: url(\([^)]*\)).*|\1|p' refs/type/css)"
ref-web auto "$url" refs/type/NotoSC-300.ttf
