import zipfile, json, hashlib, math
from PIL import Image, ImageDraw

def get_md5(path):
    with open(path,'rb') as f: return hashlib.md5(f.read()).hexdigest()

def draw_background():
    img=Image.new("RGB",(960,720),"#87CEEB"); d=ImageDraw.Draw(img)
    for i in range(360):
        c=int(135+(200-135)*i/360); d.line([(0,i),(960,i)],fill=(c,int(c*0.93),230))
    d.ellipse([(-80,420),(1040,820)],fill="#4CAF50"); d.ellipse([(-80,440),(1040,840)],fill="#388E3C")
    d.ellipse([(820,60),(920,160)],fill="#FFD700")
    for cx,cy in [(200,100),(500,80),(750,130)]:
        for ox,oy in [(0,0),(40,0),(-40,0),(20,-25),(-20,-25)]:
            d.ellipse([(cx+ox-45,cy+oy-30),(cx+ox+45,cy+oy+30)],fill="white")
    for tx in [100,300,660,860]:
        d.rectangle([(tx-12,390),(tx+12,470)],fill="#795548")
        d.ellipse([(tx-55,310),(tx+55,420)],fill="#2E7D32")
        d.ellipse([(tx-45,290),(tx+45,390)],fill="#388E3C")
    for fx in range(80,900,60):
        col=["#E91E63","#FF5722","#FFEB3B","#9C27B0"][fx//60%4]
        d.ellipse([(fx,465),(fx+18,483)],fill=col)
    img.save("bg_final.png","PNG")

def draw_ball():
    s=80; img=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.ellipse([(7,7),(s-7,s-7)],fill="#FF69B4",outline="#FFB6C1",width=3)
    d.ellipse([(20,14),(38,28)],fill=(255,255,255,120))
    d.ellipse([(22,30),(31,39)],fill="#1A1A1A"); d.ellipse([(46,30),(55,39)],fill="#1A1A1A")
    d.ellipse([(24,32),(27,35)],fill="white"); d.ellipse([(48,32),(51,35)],fill="white")
    d.arc([(22,40),(54,60)],start=10,end=170,fill="#1A1A1A",width=3)
    img.save("ball_final.png","PNG")

def draw_paddle():
    W,H=200,40; img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle([(3,5),(W-1,H+2)],radius=18,fill=(0,0,0,60))
    d.rounded_rectangle([(0,0),(W-4,H-4)],radius=18,fill="#FF7043")
    d.rounded_rectangle([(0,0),(W-4,H//2)],radius=18,fill="#FF8A65")
    for lx in range(30,W-20,28): d.line([(lx,4),(lx+8,H-8)],fill="#E64A19",width=2)
    d.rounded_rectangle([(0,0),(W-4,H-4)],radius=18,outline="#BF360C",width=2)
    img.save("paddle_final.png","PNG")

def draw_msgbox():
    """نجمة ملونة في وسط الشاشة تعرض الرسائل"""
    W,H=100,100; img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    cx,cy=W//2,H//2; pts=[]
    for i in range(10):
        r=46 if i%2==0 else 20
        a=math.pi/2+i*math.pi/5
        pts.append((cx+r*math.cos(a),cy-r*math.sin(a)))
    d.polygon(pts,fill="#FFD700",outline="#FF6B35")
    d.ellipse([(cx-18,cy-18),(cx+18,cy+18)],fill="#FF6B35")
    img.save("msg_final.png","PNG")

def create_sb3():
    bgm=get_md5("bg_final.png"); bm=get_md5("ball_final.png")
    pm=get_md5("paddle_final.png"); mm=get_md5("msg_final.png")

    VX="var_vx"; VY="var_vy"; SC="var_score"; RN="var_rnd"

    # broadcast IDs and names
    BIDS={
        "b10":("msg10","واصل!"),   "b30":("msg30","عمل جيد!"),
        "b50":("msg50","ممتاز!"),  "b200":("msg200","رائع!"),
        "br1":("msgr1","انت بطل!"),"br2":("msgr2","استمر لا تتوقف!"),
        "br3":("msgr3","رائع جدا!"),"br4":("msgr4","لا شيء يوقفك!")
    }

    def vr(vid,vn,par):
        return {"opcode":"data_variable","next":None,"parent":par,"inputs":{},
                "fields":{"VARIABLE":[vn,vid]},"shadow":False,"topLevel":False}

    def bc_send(bid,par,nxt=None):
        bname=BIDS[bid][0]
        return {"opcode":"event_broadcast","next":nxt,"parent":par,
                "inputs":{"BROADCAST_INPUT":[1,[11,bname,bid]]},"fields":{},"shadow":False,"topLevel":False}

    # ── Ball blocks ──────────────────────────────────────────
    B={
        "e1":{"opcode":"event_whenflagclicked","next":"b1","parent":None,"inputs":{},"fields":{},"shadow":False,"topLevel":True,"x":20,"y":20},
        "b1":{"opcode":"data_setvariableto","next":"b2","parent":"e1","inputs":{"VALUE":[1,[10,"0"]]},"fields":{"VARIABLE":["النقاط",SC]},"shadow":False,"topLevel":False},
        "b2":{"opcode":"data_setvariableto","next":"b3","parent":"b1","inputs":{"VALUE":[1,[4,"4.5"]]},"fields":{"VARIABLE":["VX",VX]},"shadow":False,"topLevel":False},
        "b3":{"opcode":"data_setvariableto","next":"b4","parent":"b2","inputs":{"VALUE":[1,[4,"-4.5"]]},"fields":{"VARIABLE":["VY",VY]},"shadow":False,"topLevel":False},
        "b4":{"opcode":"motion_gotoxy","next":"b5","parent":"b3","inputs":{"X":[1,[4,"0"]],"Y":[1,[4,"120"]]},"fields":{},"shadow":False,"topLevel":False},
        "b5":{"opcode":"control_forever","next":None,"parent":"b4","inputs":{"SUBSTACK":[2,"b6"]},"fields":{},"shadow":False,"topLevel":False},
        # move
        "b6":{"opcode":"motion_changexby","next":"b7","parent":"b5","inputs":{"DX":[3,"b6v",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b6v":vr(VX,"VX","b6"),
        "b7":{"opcode":"motion_changeyby","next":"b8","parent":"b6","inputs":{"DY":[3,"b7v",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b7v":vr(VY,"VY","b7"),
        # right wall
        "b8":{"opcode":"control_if","next":"b9","parent":"b7","inputs":{"CONDITION":[2,"b8c"],"SUBSTACK":[2,"b8s"]},"fields":{},"shadow":False,"topLevel":False},
        "b8c":{"opcode":"operator_gt","next":None,"parent":"b8","inputs":{"OPERAND1":[3,"b8cx",[4,""]],"OPERAND2":[1,[4,"215"]]},"fields":{},"shadow":False,"topLevel":False},
        "b8cx":{"opcode":"motion_xposition","next":None,"parent":"b8c","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "b8s":{"opcode":"data_setvariableto","next":None,"parent":"b8","inputs":{"VALUE":[3,"b8sm",[4,"0"]]},"fields":{"VARIABLE":["VX",VX]},"shadow":False,"topLevel":False},
        "b8sm":{"opcode":"operator_subtract","next":None,"parent":"b8s","inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"b8vx",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b8vx":vr(VX,"VX","b8sm"),
        # left wall
        "b9":{"opcode":"control_if","next":"b10","parent":"b8","inputs":{"CONDITION":[2,"b9c"],"SUBSTACK":[2,"b9s"]},"fields":{},"shadow":False,"topLevel":False},
        "b9c":{"opcode":"operator_lt","next":None,"parent":"b9","inputs":{"OPERAND1":[3,"b9cx",[4,""]],"OPERAND2":[1,[4,"-215"]]},"fields":{},"shadow":False,"topLevel":False},
        "b9cx":{"opcode":"motion_xposition","next":None,"parent":"b9c","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "b9s":{"opcode":"data_setvariableto","next":None,"parent":"b9","inputs":{"VALUE":[3,"b9sm",[4,"0"]]},"fields":{"VARIABLE":["VX",VX]},"shadow":False,"topLevel":False},
        "b9sm":{"opcode":"operator_subtract","next":None,"parent":"b9s","inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"b9vx",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b9vx":vr(VX,"VX","b9sm"),
        # top wall
        "b10":{"opcode":"control_if","next":"b11","parent":"b9","inputs":{"CONDITION":[2,"b10c"],"SUBSTACK":[2,"b10s"]},"fields":{},"shadow":False,"topLevel":False},
        "b10c":{"opcode":"operator_gt","next":None,"parent":"b10","inputs":{"OPERAND1":[3,"b10cy",[4,""]],"OPERAND2":[1,[4,"165"]]},"fields":{},"shadow":False,"topLevel":False},
        "b10cy":{"opcode":"motion_yposition","next":None,"parent":"b10c","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "b10s":{"opcode":"data_setvariableto","next":None,"parent":"b10","inputs":{"VALUE":[3,"b10sm",[4,"0"]]},"fields":{"VARIABLE":["VY",VY]},"shadow":False,"topLevel":False},
        "b10sm":{"opcode":"operator_subtract","next":None,"parent":"b10s","inputs":{"NUM1":[1,[4,"0"]],"NUM2":[3,"b10vy",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b10vy":vr(VY,"VY","b10sm"),
        # paddle
        "b11":{"opcode":"control_if","next":"b12","parent":"b10","inputs":{"CONDITION":[2,"b11c"],"SUBSTACK":[2,"b11s"]},"fields":{},"shadow":False,"topLevel":False},
        "b11c":{"opcode":"sensing_touchingobject","next":None,"parent":"b11","inputs":{"TOUCHINGOBJECTMENU":[1,"b11cm"]},"fields":{},"shadow":False,"topLevel":False},
        "b11cm":{"opcode":"sensing_touchingobjectmenu","next":None,"parent":"b11c","inputs":{},"fields":{"TOUCHINGOBJECTMENU":["Paddle",None]},"shadow":True,"topLevel":False},
        "b11s":{"opcode":"data_setvariableto","next":"b11s2","parent":"b11","inputs":{"VALUE":[3,"b11sv",[4,"0"]]},"fields":{"VARIABLE":["VY",VY]},"shadow":False,"topLevel":False},
        "b11sv":{"opcode":"operator_mathop","next":None,"parent":"b11s","inputs":{"NUM":[3,"b11sq",[4,"0"]]},"fields":{"OPERATOR":["sqrt",None]},"shadow":False,"topLevel":False},
        "b11sq":{"opcode":"operator_multiply","next":None,"parent":"b11sv","inputs":{"NUM1":[3,"b11v1",[4,""]],"NUM2":[3,"b11v2",[4,""]]},"fields":{},"shadow":False,"topLevel":False},
        "b11v1":vr(VY,"VY","b11sq"),"b11v2":vr(VY,"VY","b11sq"),
        "b11s2":{"opcode":"data_changevariableby","next":"b11s3","parent":"b11s","inputs":{"VALUE":[1,[4,"1"]]},"fields":{"VARIABLE":["النقاط",SC]},"shadow":False,"topLevel":False},
        # milestone checks (broadcasts - no wait, game continues)
        "b11s3":{"opcode":"control_if","next":"b11s4","parent":"b11s2","inputs":{"CONDITION":[2,"b11s3c"],"SUBSTACK":[2,"b11s3b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s3c":{"opcode":"operator_equals","next":None,"parent":"b11s3","inputs":{"OPERAND1":[3,"b11s3cv",[10,""]],"OPERAND2":[1,[10,"10"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s3cv":vr(SC,"النقاط","b11s3c"),"b11s3b":bc_send("b10","b11s3"),

        "b11s4":{"opcode":"control_if","next":"b11s5","parent":"b11s3","inputs":{"CONDITION":[2,"b11s4c"],"SUBSTACK":[2,"b11s4b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s4c":{"opcode":"operator_equals","next":None,"parent":"b11s4","inputs":{"OPERAND1":[3,"b11s4cv",[10,""]],"OPERAND2":[1,[10,"30"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s4cv":vr(SC,"النقاط","b11s4c"),"b11s4b":bc_send("b30","b11s4"),

        "b11s5":{"opcode":"control_if","next":"b11s6","parent":"b11s4","inputs":{"CONDITION":[2,"b11s5c"],"SUBSTACK":[2,"b11s5b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s5c":{"opcode":"operator_equals","next":None,"parent":"b11s5","inputs":{"OPERAND1":[3,"b11s5cv",[10,""]],"OPERAND2":[1,[10,"50"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s5cv":vr(SC,"النقاط","b11s5c"),"b11s5b":bc_send("b50","b11s5"),

        "b11s6":{"opcode":"control_if","next":"b11s7","parent":"b11s5","inputs":{"CONDITION":[2,"b11s6c"],"SUBSTACK":[2,"b11s6b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s6c":{"opcode":"operator_equals","next":None,"parent":"b11s6","inputs":{"OPERAND1":[3,"b11s6cv",[10,""]],"OPERAND2":[1,[10,"200"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s6cv":vr(SC,"النقاط","b11s6c"),"b11s6b":bc_send("b200","b11s6"),

        "b11s7":{"opcode":"control_if","next":None,"parent":"b11s6","inputs":{"CONDITION":[2,"b11s7c"],"SUBSTACK":[2,"b11s7rnd"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7c":{"opcode":"operator_and","next":None,"parent":"b11s7","inputs":{"OPERAND1":[2,"b11s7gt"],"OPERAND2":[2,"b11s7mod"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7gt":{"opcode":"operator_gt","next":None,"parent":"b11s7c","inputs":{"OPERAND1":[3,"b11s7gtv",[10,""]],"OPERAND2":[1,[10,"200"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7gtv":vr(SC,"النقاط","b11s7gt"),
        "b11s7mod":{"opcode":"operator_equals","next":None,"parent":"b11s7c","inputs":{"OPERAND1":[3,"b11s7mop",[4,""]],"OPERAND2":[1,[10,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7mop":{"opcode":"operator_mod","next":None,"parent":"b11s7mod","inputs":{"NUM1":[3,"b11s7ms",[4,""]],"NUM2":[1,[4,"100"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7ms":vr(SC,"النقاط","b11s7mop"),
        "b11s7rnd":{"opcode":"data_setvariableto","next":"b11s7r1","parent":"b11s7","inputs":{"VALUE":[3,"b11s7ro",[4,""]]},"fields":{"VARIABLE":["RND",RN]},"shadow":False,"topLevel":False},
        "b11s7ro":{"opcode":"operator_random","next":None,"parent":"b11s7rnd","inputs":{"FROM":[1,[4,"1"]],"TO":[1,[4,"4"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r1":{"opcode":"control_if","next":"b11s7r2","parent":"b11s7rnd","inputs":{"CONDITION":[2,"b11s7r1c"],"SUBSTACK":[2,"b11s7r1b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r1c":{"opcode":"operator_equals","next":None,"parent":"b11s7r1","inputs":{"OPERAND1":[3,"b11s7r1v",[4,""]],"OPERAND2":[1,[4,"1"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r1v":vr(RN,"RND","b11s7r1c"),"b11s7r1b":bc_send("br1","b11s7r1"),
        "b11s7r2":{"opcode":"control_if","next":"b11s7r3","parent":"b11s7r1","inputs":{"CONDITION":[2,"b11s7r2c"],"SUBSTACK":[2,"b11s7r2b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r2c":{"opcode":"operator_equals","next":None,"parent":"b11s7r2","inputs":{"OPERAND1":[3,"b11s7r2v",[4,""]],"OPERAND2":[1,[4,"2"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r2v":vr(RN,"RND","b11s7r2c"),"b11s7r2b":bc_send("br2","b11s7r2"),
        "b11s7r3":{"opcode":"control_if","next":"b11s7r4","parent":"b11s7r2","inputs":{"CONDITION":[2,"b11s7r3c"],"SUBSTACK":[2,"b11s7r3b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r3c":{"opcode":"operator_equals","next":None,"parent":"b11s7r3","inputs":{"OPERAND1":[3,"b11s7r3v",[4,""]],"OPERAND2":[1,[4,"3"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r3v":vr(RN,"RND","b11s7r3c"),"b11s7r3b":bc_send("br3","b11s7r3"),
        "b11s7r4":{"opcode":"control_if","next":None,"parent":"b11s7r3","inputs":{"CONDITION":[2,"b11s7r4c"],"SUBSTACK":[2,"b11s7r4b"]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r4c":{"opcode":"operator_equals","next":None,"parent":"b11s7r4","inputs":{"OPERAND1":[3,"b11s7r4v",[4,""]],"OPERAND2":[1,[4,"4"]]},"fields":{},"shadow":False,"topLevel":False},
        "b11s7r4v":vr(RN,"RND","b11s7r4c"),"b11s7r4b":bc_send("br4","b11s7r4"),

        # floor reset
        "b12":{"opcode":"control_if","next":None,"parent":"b11","inputs":{"CONDITION":[2,"b12c"],"SUBSTACK":[2,"b12s"]},"fields":{},"shadow":False,"topLevel":False},
        "b12c":{"opcode":"operator_lt","next":None,"parent":"b12","inputs":{"OPERAND1":[3,"b12cy",[4,""]],"OPERAND2":[1,[4,"-165"]]},"fields":{},"shadow":False,"topLevel":False},
        "b12cy":{"opcode":"motion_yposition","next":None,"parent":"b12c","inputs":{},"fields":{},"shadow":False,"topLevel":False},
        "b12s":{"opcode":"motion_gotoxy","next":"b12s2","parent":"b12","inputs":{"X":[1,[4,"0"]],"Y":[1,[4,"120"]]},"fields":{},"shadow":False,"topLevel":False},
        "b12s2":{"opcode":"data_setvariableto","next":None,"parent":"b12s","inputs":{"VALUE":[1,[10,"0"]]},"fields":{"VARIABLE":["النقاط",SC]},"shadow":False,"topLevel":False},
    }

    # ── Paddle blocks ─────────────────────────────────────────
    P={
        "pe":{"opcode":"event_whenflagclicked","next":"pf","parent":None,"inputs":{},"fields":{},"shadow":False,"topLevel":True,"x":20,"y":20},
        "pf":{"opcode":"control_forever","next":None,"parent":"pe","inputs":{"SUBSTACK":[2,"py"]},"fields":{},"shadow":False,"topLevel":False},
        "py":{"opcode":"motion_sety","next":"px","parent":"pf","inputs":{"Y":[1,[4,"-150"]]},"fields":{},"shadow":False,"topLevel":False},
        "px":{"opcode":"motion_setx","next":None,"parent":"py","inputs":{"X":[3,"pmx",[4,"0"]]},"fields":{},"shadow":False,"topLevel":False},
        "pmx":{"opcode":"sensing_mousex","next":None,"parent":"px","inputs":{},"fields":{},"shadow":False,"topLevel":False},
    }

    # ── MsgBox blocks: receive broadcast → say for 5 secs (independent, ball continues) ──
    MB={}
    positions=[(20,20),(220,20),(420,20),(620,20),(20,120),(220,120),(420,120),(620,120)]
    msgs=[("b10","واصل!"),("b30","عمل جيد!"),("b50","ممتاز!"),("b200","رائع!"),
          ("br1","انت بطل!"),("br2","استمر لا تتوقف!"),("br3","رائع جدا!"),("br4","لا شيء يوقفك!")]
    for i,(bid,txt) in enumerate(msgs):
        bname=BIDS[bid][0]; x,y=positions[i]
        hid=f"mh_{bid}"; sid=f"ms_{bid}"
        MB[hid]={"opcode":"event_whenbroadcastreceived","next":sid,"parent":None,"inputs":{},
                 "fields":{"BROADCAST_OPTION":[bname,bid]},"shadow":False,"topLevel":True,"x":x,"y":y}
        MB[sid]={"opcode":"looks_sayforsecs","next":None,"parent":hid,
                 "inputs":{"MESSAGE":[1,[10,txt]],"SECS":[1,[4,"5"]]},"fields":{},"shadow":False,"topLevel":False}

    stage_broadcasts={bid:BIDS[bid][0] for bid in BIDS}

    project={
        "targets":[
            {"isStage":True,"name":"Stage",
             "variables":{VX:["VX",4.5],VY:["VY",-4.5],SC:["النقاط",0],RN:["RND",0]},
             "lists":{},"broadcasts":stage_broadcasts,"blocks":{},"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":bgm,"name":"backdrop1","md5ext":f"{bgm}.png","dataFormat":"png","rotationCenterX":480,"rotationCenterY":360}],
             "sounds":[],"volume":100,"layerOrder":0},
            {"isStage":False,"name":"Ball","variables":{},"lists":{},"broadcasts":{},"blocks":B,"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":bm,"name":"ball","md5ext":f"{bm}.png","dataFormat":"png","rotationCenterX":40,"rotationCenterY":40}],
             "sounds":[],"volume":100,"layerOrder":1,"visible":True,"x":0,"y":120,"size":75,
             "direction":90,"draggable":False,"rotationStyle":"don't rotate"},
            {"isStage":False,"name":"Paddle","variables":{},"lists":{},"broadcasts":{},"blocks":P,"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":pm,"name":"paddle","md5ext":f"{pm}.png","dataFormat":"png","rotationCenterX":100,"rotationCenterY":20}],
             "sounds":[],"volume":100,"layerOrder":2,"visible":True,"x":0,"y":-150,"size":100,
             "direction":90,"draggable":False,"rotationStyle":"don't rotate"},
            {"isStage":False,"name":"MsgBox","variables":{},"lists":{},"broadcasts":{},"blocks":MB,"comments":{},
             "currentCostume":0,
             "costumes":[{"assetId":mm,"name":"star","md5ext":f"{mm}.png","dataFormat":"png","rotationCenterX":50,"rotationCenterY":50}],
             "sounds":[],"volume":100,"layerOrder":3,"visible":True,"x":0,"y":50,"size":60,
             "direction":90,"draggable":False,"rotationStyle":"don't rotate"},
        ],
        "monitors":[{"id":SC,"mode":"default","opcode":"data_variable","params":{"VARIABLE":"النقاط"},
                     "spriteName":None,"value":0,"width":0,"height":0,"x":10,"y":10,"visible":True,
                     "sliderMin":0,"sliderMax":100,"isDiscrete":True}],
        "meta":{"semver":"3.0.0","vm":"0.2.0","agent":"Mozilla/5.0"}
    }

    with zipfile.ZipFile("PingPong_Game.sb3",'w',zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('project.json',json.dumps(project,ensure_ascii=False))
        zf.write("bg_final.png",f"{bgm}.png"); zf.write("ball_final.png",f"{bm}.png")
        zf.write("paddle_final.png",f"{pm}.png"); zf.write("msg_final.png",f"{mm}.png")
    print("SB3 OK")

draw_background(); draw_ball(); draw_paddle(); draw_msgbox(); create_sb3(); print("Done!")
