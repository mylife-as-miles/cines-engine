"""Contact sheet of the screens group's stills (labels on the sheet only)."""
import sys, cv2, numpy as np
O = sys.argv[1]
ROWS = [
 [("call_window", n) for n in ["call_live_t1", "call_waiting_t1", "call_golive_t11", "call_golive_t15", "call_golive_t26", "call_wave_t07", "call_full_live_t1", "pin_laptop_live"]],
 [("call_window", n) for n in ["pin_over_live", "pin_laptop_waiting"]] + [("speaker_light", n) for n in ["speaker_turn_t04", "speaker_turn_t095", "speaker_turn_t20", "standin_speaker"]],
 [("phone_status", n) for n in ["phone_noservice_t16", "phone_connected_t075", "phone_connected_t24", "phone_words_noservice_t16", "phone_insert_noservice_t16", "phone_insert_connected_t24", "phone_insert_connected_fill12", "phone_paths_t26"]],
 [("phone_status", n) for n in ["pin_phone_noservice", "pin_phone_connected", "pin_phonebig_words_noservice", "pin_phonebig_words_connected"]] + [("platform_panel", n) for n in ["panel_arrive_t13", "panel_arrive_t38", "panel_monitor_t2", "pin_monitor_panel"]],
 [("lobby", n) for n in ["lobby_turn_t14", "lobby_held_t2", "lobby_link_t22", "lobby_link_t32", "lobby_fold_t05", "lobby_fold_t075", "lobby_fold_t26", "lobby_fold_unlit_t29"]],
 [("lobby", n) for n in ["lobby_cold_t2", "lobby_fill_t09", "lobby_fill_t26", "lobby_monitor_t1", "pin_monitor_lobby", "pin_phone_lobby"]],
]
CW, CH, LB, PAD, COLS = 400, 225, 26, 10, 8
W = PAD + COLS * (CW + PAD)
H = PAD + len(ROWS) * (CH + LB + PAD)
sheet = np.full((H, W, 3), 22, np.uint8)
for r, cells in enumerate(ROWS):
    y = PAD + r * (CH + LB + PAD)
    for c, (grp, n) in enumerate(cells):
        x = PAD + c * (CW + PAD)
        im = cv2.imread(f"{O}/{n}.jpg")
        if im is None:
            print("missing", n); continue
        h, w = im.shape[:2]; k = min(CW / w, CH / h)
        t = cv2.resize(im, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
        cell = np.zeros((CH, CW, 3), np.uint8); oy, ox = (CH - t.shape[0]) // 2, (CW - t.shape[1]) // 2
        cell[oy:oy + t.shape[0], ox:ox + t.shape[1]] = t
        sheet[y:y + CH, x:x + CW] = cell
        cv2.putText(sheet, f"{grp}  {n}", (x + 2, y + CH + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 205, 210), 1, cv2.LINE_AA)
cv2.imwrite(f"{O}/sheet.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(sheet.shape)
