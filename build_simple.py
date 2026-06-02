"""
PingPong_Simple.sb3 - نسخة مبسطة للاطفال بدون رسائل
تحتوي فقط على: حركة الكرة + ارتداد من الجدران + المضرب + النقاط
"""
import zipfile, json, hashlib
from PIL import Image, ImageDraw

def get_md5(path):
    with open(path,'rb') as f: return hashlib.md5(f.read()).hexdigest()

def create_simple_sb3():
    bgm = get_md5("bg_final.png")
    bm  = get_md5("ball_final.png")
    pm  = get_md5("paddle_final.png")

    SC = "vs_score"; VX = "vs_vx"; VY = "vs_vy"

    def vr(vid, vn, par):
        return {"opcode":"data_variable","next":None,"parent":par,
                "inputs":{},"fields":{"VARIABLE":[vn,vid]},
                "shadow":False,"topLevel":False}

    # ── Ball blocks (بسيطة جداً) ────────────────────────────
    B = {
        # عند الضغط على العلم الاخضر
        "e1": {"opcode":"event_whenflagclicked","next":"s1","parent":None,
               "inputs":{},"fields":{},"shadow":False,"topLevel":True,"x":20,"y":20},
        # صفّر النقاط
        "s1": {"opcode":"data_setvariableto","next":"s2","parent":"e1",
               "inputs":{"VALUE":[1,[10,"0"]]},"fields":{"VARIABLE":["النقاط",SC]},
               "shadow":False,"topLevel":False},
        # اضبط VX=4
        "s2": {"opcode":"data_setvariableto","next":"s3","parent":"s1",
               "inputs":{"VALUE":[1,[4,"4"]]},"fields":{"VARIABLE":["VX",VX]},
               "shadow":False,"topLevel":False},
        # اضبط VY=-4
        "s3": {"opcode":"data_setvariableto","next":"s4","parent":"s2",
               "inputs":{"VALUE":[1,[4,"-4"]]},"fields":{"VARIABLE":["VY",VY]},
               "shadow":False,"topLevel":False},
        # ابدأ من المنتصف أعلى
        "s4": {"opcode":"motion_gotoxy","next":"lp","parent":"s3",
               "inputs":{"X":[1,[4,"0"]],"Y":[1,[4,"120"]]},"fields":{},
               "shadow":False,"topLevel":False},
        # حلقة للأبد
        "lp": {"opcode":"control_forever","next":None,"parent":"s4",
               "inputs":{"SUBSTACK":[2,"mv_x"]},"fields":{},"shadow":False,"topLevel":False},

        # تحرك: change x by VX
        "mv_x": {"opcode":"motion_changexby","next":"mv_y","parent":"lp",
                 "inputs":{"DX":[3,"mv_xv",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "mv_xv": vr(VX,"VX","mv_x"),
        # تحرك: change y by VY
        "mv_y": {"opcode":"motion_changeyby","next":"wr","parent":"mv_x",
                 "inputs":{"DY":[3,"mv_yv",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "mv_yv": vr(VY,"VY","mv_y"),

        # الجدار الأيمن
        "wr": {"opcode":"control_if","next":"wl","parent":"mv_y",
               "inputs":{"CONDITION":[2,"wrc"],"SUBSTACK":[2,"wrs"]},"fields":{},"shadow":False,"topLevel":False},
        "wrc": {"opcode":"operator_gt","next":None,"parent":"wr",
                "inputs":{"OPERAND1":[3,"wrx",[4,""]],"OPERAND2":[1,[4,"215"]]},"fields":{},"shadow":False,"topLevel":False},
        "wrx": {"opcode":"motion_xposition","next":None,"parent":"wrc","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "wrs": {"opcode":"data_setvariableto","next":None,"parent":"wr",
                "inputs":{"VALUE":[3,"wrn",[4,"0"]]},"fields":{"VARIABLE":["VX",VX]},"shadow":False,"topLevel":False},
        "wrn": {"opcode":"operator_subtract","next":None,"parent":"wrs",
                "inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"wrv",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "wrv": vr(VX,"VX","wrn"),

        # الجدار الأيسر
        "wl": {"opcode":"control_if","next":"wt","parent":"wr",
               "inputs":{"CONDITION":[2,"wlc"],"SUBSTACK":[2,"wls"]},"fields":{},"shadow":False,"topLevel":False},
        "wlc": {"opcode":"operator_lt","next":None,"parent":"wl",
                "inputs":{"OPERAND1":[3,"wlx",[4,""]],"OPERAND2":[1,[4,"-215"]]},"fields":{},"shadow":False,"topLevel":False},
        "wlx": {"opcode":"motion_xposition","next":None,"parent":"wlc","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "wls": {"opcode":"data_setvariableto","next":None,"parent":"wl",
                "inputs":{"VALUE":[3,"wln",[4,"0"]]},"fields":{"VARIABLE":["VX",VX]},"shadow":False,"topLevel":False},
        "wln": {"opcode":"operator_subtract","next":None,"parent":"wls",
                "inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"wlv",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "wlv": vr(VX,"VX","wln"),

        # السقف
        "wt": {"opcode":"control_if","next":"pd","parent":"wl",
               "inputs":{"CONDITION":[2,"wtc"],"SUBSTACK":[2,"wts"]},"fields":{},"shadow":False,"topLevel":False},
        "wtc": {"opcode":"operator_gt","next":None,"parent":"wt",
                "inputs":{"OPERAND1":[3,"wty",[4,""]],"OPERAND2":[1,[4,"165"]]},"fields":{},"shadow":False,"topLevel":False},
        "wty": {"opcode":"motion_yposition","next":None,"parent":"wtc","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "wts": {"opcode":"data_setvariableto","next":None,"parent":"wt",
                "inputs":{"VALUE":[3,"wtn",[4,"0"]]},"fields":{"VARIABLE":["VY",VY]},"shadow":False,"topLevel":False},
        "wtn": {"opcode":"operator_subtract","next":None,"parent":"wts",
                "inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"wtv",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "wtv": vr(VY,"VY","wtn"),

        # المضرب: ارتداد + نقطة
        "pd": {"opcode":"control_if","next":"fl","parent":"wt",
               "inputs":{"CONDITION":[2,"pdc"],"SUBSTACK":[2,"pds"]},"fields":{},"shadow":False,"topLevel":False},
        "pdc": {"opcode":"sensing_touchingobject","next":None,"parent":"pd",
                "inputs":{"TOUCHINGOBJECTMENU":[1,"pdcm"]},"fields":{},"shadow":False,"topLevel":False},
        "pdcm": {"opcode":"sensing_touchingobjectmenu","next":None,"parent":"pdc",
                 "inputs":{},"fields":{"TOUCHINGOBJECTMENU":["Paddle",None]},"shadow":True,"topLevel":False},
        # VY = sqrt(VY*VY) → قيمة موجبة = يرتد للأعلى
        "pds": {"opcode":"data_setvariableto","next":"pds2","parent":"pd",
                "inputs":{"VALUE":[3,"pdabs",[4,"0"]]},"fields":{"VARIABLE":["VY",VY]},"shadow":False,"topLevel":False},
        "pdabs": {"opcode":"operator_mathop","next":None,"parent":"pds",
                  "inputs":{"NUM":[3,"pdsq",[4,"0"]]},"fields":{"OPERATOR":["sqrt",None]},"shadow":False,"topLevel":False},
        "pdsq": {"opcode":"operator_multiply","next":None,"parent":"pdabs",
                 "inputs":{"NUM1":[3,"pdv1",[4,""]],"NUM2":[3,"pdv2",[4,""]]},"fields":{},"shadow":False,"topLevel":False},
        "pdv1": vr(VY,"VY","pdsq"), "pdv2": vr(VY,"VY","pdsq"),
        # زيادة النقاط
        "pds2": {"opcode":"data_changevariableby","next":None,"parent":"pds",
                 "inputs":{"VALUE":[1,[4,"1"]]},"fields":{"VARIABLE":["النقاط",SC]},
                 "shadow":False,"topLevel":False},

        # الأرضية: إعادة الكرة + تصفير النقاط
        "fl": {"opcode":"control_if","next":None,"parent":"pd",
               "inputs":{"CONDITION":[2,"flc"],"SUBSTACK":[2,"flr"]},"fields":{},"shadow":False,"topLevel":False},
        "flc": {"opcode":"operator_lt","next":None,"parent":"fl",
                "inputs":{"OPERAND1":[3,"fly",[4,""]],"OPERAND2":[1,[4,"-165"]]},"fields":{},"shadow":False,"topLevel":False},
        "fly": {"opcode":"motion_yposition","next":None,"parent":"flc","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "flr": {"opcode":"motion_gotoxy","next":"flr2","parent":"fl",
                "inputs":{"X":[1,[4,"0"]],"Y":[1,[4,"120"]]},"fields":{},"shadow":False,"topLevel":False},
        "flr2": {"opcode":"data_setvariableto","next":None,"parent":"flr",
                 "inputs":{"VALUE":[1,[10,"0"]]},"fields":{"VARIABLE":["النقاط",SC]},
                 "shadow":False,"topLevel":False},
    }

    # ── Paddle blocks ────────────────────────────────────────
    P = {
        "pe": {"opcode":"event_whenflagclicked","next":"pf","parent":None,
               "inputs":{},"fields":{},"shadow":False,"topLevel":True,"x":20,"y":20},
        "pf": {"opcode":"control_forever","next":None,"parent":"pe",
               "inputs":{"SUBSTACK":[2,"py"]},"fields":{},"shadow":False,"topLevel":False},
        "py": {"opcode":"motion_sety","next":"px","parent":"pf",
               "inputs":{"Y":[1,[4,"-150"]]},"fields":{},"shadow":False,"topLevel":False},
        "px": {"opcode":"motion_setx","next":None,"parent":"py",
               "inputs":{"X":[3,"pmx",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "pmx": {"opcode":"sensing_mousex","next":None,"parent":"px",
                "inputs":{},"fields":{},"shadow":False,"topLevel":False},
    }

    project = {
        "targets": [
            {"isStage":True,"name":"Stage",
             "variables":{VX:["VX",4],VY:["VY",-4],SC:["النقاط",0]},
             "lists":{},"broadcasts":{},"blocks":{},"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":bgm,"name":"backdrop1","md5ext":f"{bgm}.png",
                          "dataFormat":"png","rotationCenterX":480,"rotationCenterY":360}],
             "sounds":[],"volume":100,"layerOrder":0},
            {"isStage":False,"name":"Ball","variables":{},"lists":{},"broadcasts":{},"blocks":B,"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":bm,"name":"ball","md5ext":f"{bm}.png",
                          "dataFormat":"png","rotationCenterX":40,"rotationCenterY":40}],
             "sounds":[],"volume":100,"layerOrder":1,
             "visible":True,"x":0,"y":120,"size":75,
             "direction":90,"draggable":False,"rotationStyle":"don't rotate"},
            {"isStage":False,"name":"Paddle","variables":{},"lists":{},"broadcasts":{},"blocks":P,"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":pm,"name":"paddle","md5ext":f"{pm}.png",
                          "dataFormat":"png","rotationCenterX":100,"rotationCenterY":20}],
             "sounds":[],"volume":100,"layerOrder":2,
             "visible":True,"x":0,"y":-150,"size":100,
             "direction":90,"draggable":False,"rotationStyle":"don't rotate"},
        ],
        "monitors":[{"id":SC,"mode":"default","opcode":"data_variable",
                     "params":{"VARIABLE":"النقاط"},"spriteName":None,"value":0,
                     "width":0,"height":0,"x":10,"y":10,"visible":True,
                     "sliderMin":0,"sliderMax":100,"isDiscrete":True}],
        "meta":{"semver":"3.0.0","vm":"0.2.0","agent":"Mozilla/5.0"}
    }

    with zipfile.ZipFile("PingPong_Simple.sb3",'w',zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('project.json', json.dumps(project, ensure_ascii=False))
        zf.write("bg_final.png",     f"{bgm}.png")
        zf.write("ball_final.png",   f"{bm}.png")
        zf.write("paddle_final.png", f"{pm}.png")
    print("PingPong_Simple.sb3 created OK")

create_simple_sb3()
