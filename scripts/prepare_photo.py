"""Prepare photo/portrait-blue-whitebg.png for make_portrait_svg.py.

The portrait generator expects a light background. This one has a blue studio
background, so the subject is cut out with GrabCut (OpenCV) and the rest is
filled with white. The hint boxes are tuned for this 1024x1024 photo.

Usage: python scripts/prepare_photo.py <photo> photo/portrait-blue-whitebg.png
"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
img = cv2.imread(src)
h, w = img.shape[:2]
m = np.full((h, w), cv2.GC_BGD, np.uint8)
# probable foreground: a silhouette polygon (head + shoulders)
poly = np.array([[290,60],[640,60],[680,300],[650,540],[720,640],[790,760],[790,1023],[40,1023],[60,820],[200,640],[340,560],[290,420],[280,250]], np.int32)
cv2.fillPoly(m, [poly], cv2.GC_PR_FGD)
# sure foreground: face, shirt, suit core
for x0,y0,x1,y1 in [(370,170,610,520),(400,560,620,1023),(150,820,380,1023),(600,760,720,1023),(360,130,590,200)]:
    m[y0:y1, x0:x1] = cv2.GC_FGD
m[500:600, 592:635] = cv2.GC_BGD
m[60:120, 280:340] = cv2.GC_BGD
bgd = np.zeros((1,65)); fgd = np.zeros((1,65))
cv2.grabCut(img, m, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
fg = np.where((m==1)|(m==3),255,0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
big = 1+np.argmax(st[1:,cv2.CC_STAT_AREA]); fg = np.where(lab==big,255,0).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((11,11),np.uint8))
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((7,7),np.uint8))
# Leftover blue background next to the head and neck: blue-ish pixels above the shoulders.
b, g, r = [img[..., i].astype(int) for i in range(3)]
blue = (b - r > 40) & (b > g)
zone = np.zeros_like(fg, bool); zone[:640, :] = True; zone[520:, :430] = False
fg[blue & zone] = 0
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9,9),np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
big = 1+np.argmax(st[1:,cv2.CC_STAT_AREA]); fg = np.where(lab==big,255,0).astype(np.uint8)
fg = cv2.GaussianBlur(fg, (5,5), 0); fg = np.where(fg > 127, 255, 0).astype(np.uint8)
res = img.copy(); res[fg==0] = 255
cv2.imwrite(out, res)
