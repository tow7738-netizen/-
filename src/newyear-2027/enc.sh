# python3 music.py; python3 -m http.server 8123 &  (fonts: npm @fontsource/gowun-batang -> f/gowun, @fontsource/forum -> f/forum; mkdir out)
rm -rf fr; node cap.js all
ffmpeg -v error -y -framerate 30 -i fr/%04d.jpg -i music.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 -vf "scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 -maxrate 15M -bufsize 25M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 14.4 -movflags +faststart out/v.mp4
