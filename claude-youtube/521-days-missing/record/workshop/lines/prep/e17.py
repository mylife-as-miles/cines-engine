import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shots_lines.py',[
 (" ((.462, -.474, .657), (.588, -.466, .752)),",""),
 ("stand=[(.02, .12)],","stand=[(.02, .12), (.545, -.428)],"),
 ("(326, 290), (346, 272), (345, 190), (348, 150), (368, 116)]]),","(326, 290), (346, 272), (345, 190), (348, 150), (368, 116)],\n                  [(163.2, 354.5), (165.5, 352.1), (170.5, 350.9), (177.5, 350.1), (185.5, 350), (192.5, 350.2), (198.5, 350.9), (203.5, 351.9), (206.5, 353.1), (207.3, 355), (207.5, 359.7), (210, 359.5), (213, 360.5), (216, 363), (218.2, 367), (219.3, 371.5), (219.3, 376.5), (218.8, 381), (217, 385.5), (214.5, 390), (211.7, 393.3), (208.5, 395.2), (205, 395.9), (204.5, 398.5), (203, 401.5), (199.5, 403.7), (194.5, 404.7), (185.5, 405), (176.5, 404.8), (171, 403.8), (167.5, 401), (165.5, 397.5), (164.4, 389.5), (163.7, 379.5), (163.3, 367.5)]]),"),
 ("m = np.isin(L, [j for j in range(1, n) if st[j, 4] > 900]).astype(np.uint8); F = [cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) * np.uint8(255)]","m = np.isin(L, [j for j in range(1, n) if st[j, 4] > 900]).astype(np.uint8); F[0] = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) * np.uint8(255)"),
 ("The rough outlines come from ROOMS and the edge is found in the picture; a traced outline is taken as it is.","The rough outline of the first comes from ROOMS and its edge is found in the picture; a traced outline (and any further one) is taken as it is."),
])
edit('shaders/lines_rooms.glsl',[
 ("vec2 v=pic(i,oc+d*tf); if(any(","vec2 v=pic(i,oc+d*tf); if(v.y>1.&&v.y<1.09) v.y=.998; if(any("),
])
