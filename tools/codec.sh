#!/bin/bash
# Internal utility functions. Use the same signal path for the tests and the feature.
media_flags=(-nostdin -hide_banner -xerror -y)
colour=(-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709)
# RGB here is the AgX display rendition. Use its displayed values, with BT.709
# matrix coefficients. No HLG source samples are present in the picture.
prores_filter='format=gbrp16le,zscale=matrixin=gbr:matrix=709:rangein=full:range=limited:dither=ordered,format=yuv422p10le'
avc_filter='zscale=w=1920:h=1080:filter=spline36:matrixin=709:matrix=709:rangein=limited:range=limited:dither=ordered,format=yuv420p'
hevc_filter='zscale=matrixin=709:matrix=709:rangein=limited:range=limited:dither=ordered,format=yuv420p10le'
master_v=(-filter_threads 3 -vf "$prores_filter" "${colour[@]}" -c:v prores_ks -vendor apl0 -profile:v 3 -threads 6)
avc_v=(-filter_threads 2 -vf "$avc_filter" "${colour[@]}" -c:v libx264 -crf 15 -preset slow -bf 0 -threads 6 -g 120)
hevc_v=(-filter_threads 2 -vf "$hevc_filter" "${colour[@]}" -c:v libx265 -tag:v hvc1 -crf 16 -preset medium -g 120 -bf 0 -x265-params pools=6:frame-threads=3:no-open-gop=1)
