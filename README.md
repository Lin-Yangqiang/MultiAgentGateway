<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>时序可信的法规 Agent · Agent DFx 赛道</title>
<style>
  :root {
    --navy: #0f2747;
    --navy2: #1b3a66;
    --teal: #0e9f8e;
    --teal-l: #e3f6f3;
    --amber: #f0a020;
    --amber-l: #fff4e0;
    --red: #d94848;
    --red-l: #fdeaea;
    --blue-l: #e8f0fb;
    --ink: #1f2a37;
    --muted: #64748b;
    --line: #dbe3ee;
    --bg: #f6f8fb;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { height: 100%; background: #0b1424; overflow: hidden; }
  body { font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif; color: var(--ink); }

  /* ---------- 舞台与缩放 ---------- */
  #stage { position: absolute; left: 50%; top: 50%; width: 1280px; height: 720px; transform-origin: center center; }
  .slide { position: absolute; inset: 0; width: 1280px; height: 720px; background: var(--bg); overflow: hidden;
           display: none; padding: 56px 64px 48px; }
  .slide.active { display: block; }

  /* ---------- 通用版式 ---------- */
  .kicker { font-size: 15px; letter-spacing: 2px; color: var(--teal); font-weight: 700; margin-bottom: 6px; }
  h2 { font-size: 34px; color: var(--navy); font-weight: 800; line-height: 1.25; }
  h2 em { font-style: normal; color: var(--teal); }
  .lead { font-size: 17px; color: var(--muted); margin-top: 8px; line-height: 1.6; }
  .body { position: absolute; left: 64px; right: 64px; top: 150px; bottom: 56px; }
  .footer { position: absolute; left: 64px; right: 64px; bottom: 18px; display: flex; justify-content: space-between;
            font-size: 12px; color: #9aa7b8; }
  .row { display: flex; gap: 20px; }
  .col { flex: 1; min-width: 0; }
  .card { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; }
  .card h3 { font-size: 20px; color: var(--navy); margin-bottom: 8px; }
  .card p, .card li { font-size: 16.5px; line-height: 1.7; color: #334155; }
  .card ul { padding-left: 18px; }
  .tag { display: inline-block; font-size: 12px; padding: 2px 10px; border-radius: 999px; font-weight: 700; }
  .t-teal { background: var(--teal-l); color: var(--teal); }
  .t-amber { background: var(--amber-l); color: #b86e00; }
  .t-red { background: var(--red-l); color: var(--red); }
  .t-blue { background: var(--blue-l); color: var(--navy2); }
  .note { font-size: 12px; color: #8a97a8; line-height: 1.5; }
  .hl { color: var(--teal); font-weight: 700; }
  .warn { color: var(--red); font-weight: 700; }
  code, .mono { font-family: Consolas, "Cascadia Mono", "Courier New", monospace; }
  table { border-collapse: collapse; width: 100%; background: #fff; border-radius: 10px; overflow: hidden; }
  th { background: var(--navy); color: #fff; font-size: 15px; padding: 10px 14px; text-align: left; font-weight: 700; }
  td { font-size: 15.5px; padding: 10px 14px; border-bottom: 1px solid var(--line); line-height: 1.5; vertical-align: top; }
  tr:last-child td { border-bottom: none; }
  .tbd { color: #a0aec0; font-style: italic; border: 1px dashed #c3cedb; border-radius: 6px; padding: 1px 8px; font-size: 13px; }
  .arrow { display: flex; align-items: center; justify-content: center; color: var(--teal); font-size: 24px; font-weight: 800; }
  .callout { border-left: 5px solid var(--teal); background: #fff; padding: 12px 18px; border-radius: 0 10px 10px 0; font-size: 16px; line-height: 1.6; }
  .callout.amber { border-left-color: var(--amber); }
  .callout.red { border-left-color: var(--red); }

  /* ---------- 封面 / 结尾 ---------- */
  .cover { background: radial-gradient(circle at 85% 20%, #1e4f8a 0%, var(--navy) 55%, #081a33 100%); color: #fff; }
  .cover .kicker { color: #5fe0cf; }
  .cover h1 { font-size: 60px; font-weight: 900; margin-top: 120px; letter-spacing: 2px; }
  .cover .sub { font-size: 24px; color: #c9d6ea; margin-top: 20px; line-height: 1.6; }
  .cover .chips { display: flex; gap: 14px; margin-top: 46px; flex-wrap: wrap; }
  .cover .chip { border: 1px solid #4d79b3; background: rgba(255,255,255,.06); padding: 10px 18px; border-radius: 10px; font-size: 18px; }
  .cover .chip b { color: #5fe0cf; margin-right: 6px; }
  .cover .meta { position: absolute; left: 64px; bottom: 56px; font-size: 16px; color: #9fb3cf; line-height: 1.8; }
  .cover .clock { position: absolute; right: 70px; top: 80px; width: 300px; height: 345px; opacity: .9; }

  /* ---------- 大数字 ---------- */
  .stat { background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; flex: 1; }
  .stat .num { font-size: 46px; font-weight: 900; color: var(--navy); line-height: 1.1; }
  .stat .num small { font-size: 20px; color: var(--muted); font-weight: 700; margin-left: 4px; }
  .stat .lbl { font-size: 15px; color: #334155; margin-top: 8px; line-height: 1.55; }
  .stat .src { font-size: 12px; color: #8a97a8; margin-top: 8px; }
  .stat.red .num { color: var(--red); }
  .stat.teal .num { color: var(--teal); }
  .stat.amber .num { color: #d68400; }

  /* ---------- 流程 ---------- */
  .flow { display: flex; align-items: stretch; gap: 8px; }
  .step { flex: 1; background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 14px 12px; font-size: 15px; line-height: 1.55; }
  .step b { display: block; color: var(--navy); font-size: 16px; margin-bottom: 4px; }
  .step.llm { border-top: 4px solid var(--amber); }
  .step.det { border-top: 4px solid var(--teal); }
  .step.out { border-top: 4px solid var(--navy); }
  .legend { display: flex; gap: 18px; font-size: 13px; color: var(--muted); align-items: center; }
  .legend i { display: inline-block; width: 14px; height: 4px; margin-right: 6px; vertical-align: middle; }

  /* ---------- 架构图 ---------- */
  .lane { display: flex; gap: 10px; align-items: stretch; }
  .lane-label { width: 112px; flex: none; border-radius: 10px; color: #fff; font-weight: 800; font-size: 18px;
                display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; line-height: 1.4; }
  .lane-label span { font-size: 12.5px; font-weight: 400; opacity: .9; }
  .lane-label .mw { font-style: normal; font-family: Consolas, monospace; font-size: 10.5px; font-weight: 400;
                    margin-top: 5px; background: rgba(255,255,255,.18); padding: 1px 5px; border-radius: 4px; }
  .box { flex: 1; background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 14px 14px; font-size: 15px; line-height: 1.55; }
  .box b { color: var(--navy); display: block; font-size: 16.5px; margin-bottom: 4px; }
  .box.det { border-left: 4px solid var(--teal); }
  .box.llm { border-left: 4px solid var(--amber); }

  /* ---------- 对话样例 ---------- */
  .chat { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 16px 18px; font-size: 15.5px; line-height: 1.65; }
  .chat .q { background: var(--blue-l); border-radius: 10px; padding: 8px 12px; margin-bottom: 10px; }
  .chat .a { border-left: 3px solid var(--teal); padding-left: 12px; }
  .chat .trace { margin-top: 8px; font-size: 12.5px; color: var(--muted); background: #f3f6fa; border-radius: 8px; padding: 8px 10px; }
  pre.asp { background: #0f1c30; color: #d6e2f5; border-radius: 10px; padding: 14px 16px; font-size: 13px; line-height: 1.6; overflow: hidden; }
  pre.asp .c { color: #7f93b0; }
  pre.asp .k { color: #5fe0cf; }

  /* ---------- 控件 ---------- */
  #progress { position: fixed; left: 0; bottom: 0; height: 3px; background: var(--teal); transition: width .25s; z-index: 10; }
  #hint { position: fixed; right: 14px; top: 10px; color: #6b7c96; font-size: 12px; z-index: 10; font-family: sans-serif;
          background: rgba(255,255,255,.85); padding: 4px 10px; border-radius: 6px; transition: opacity .6s; }
  #hint.gone { opacity: 0; pointer-events: none; }
  .dense td { font-size: 14.5px; padding: 8px 14px; }
  .dense .card p, .dense .card li { font-size: 15px; }
  .card p.note { font-size: 12.5px; color: #8a97a8; }
  .eval td { font-size: 14.5px; padding: 7px 12px; }
  .eval th { font-size: 14px; padding: 8px 12px; }
  .eval td.d { color: var(--teal); font-weight: 800; background: var(--teal-l); }
  .eval .tbd { white-space: nowrap; font-size: 12px; padding: 1px 6px; }
  .eval .m { font-size: 11px; color: #8a97a8; border: 1px solid var(--line); border-radius: 4px; padding: 0 4px; }
  .eval .lead { font-size: 15px; }
  .card ul.lim li { font-size: 13.5px; line-height: 1.55; }
  .eval table.bytype td, .eval table.bytype th { padding: 7px 8px; }
  .eval tr.hot td { background: var(--red-l); font-weight: 700; }
  .eval tr.hot td.d { background: var(--teal-l); }
  .mwt tr.own td { background: var(--teal-l); }
  .dense .mwt td { font-size: 14px; padding: 6px 12px; }
  .layers { display: flex; flex-direction: column; gap: 5px; font-size: 13px; }
  .layers .lr { display: flex; gap: 5px; }
  .layers .lr span { flex: 1; text-align: center; border-radius: 6px; padding: 4px 6px; background: var(--blue-l); color: var(--navy2); }
  .layers .lr span.sv { background: #fff4e0; color: #8a5a00; }
  .layers .lr span.co { background: var(--teal-l); color: #0b6f63; flex: 1.4; }
  .layers .lr span.st { background: #eef1f5; color: #475569; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .dfx .card { padding: 12px 16px; }
  .dfx .card h3 { font-size: 17px; margin-bottom: 6px; }
  .dfx .card li { font-size: 14px; line-height: 1.6; }
  table.kv { background: transparent; }
  table.kv td { font-size: 13.5px; padding: 3px 8px 3px 0; border-bottom: 1px dashed var(--line); line-height: 1.45; }
  table.kv td:first-child { color: var(--muted); white-space: nowrap; width: 1%; padding-right: 14px; }
  .atk { display: flex; gap: 10px; }
  .atk > div { flex: 1; display: flex; align-items: center; gap: 8px; background: #f6f8fb; border-radius: 8px; padding: 6px 10px; }
  .atk .big { font-size: 26px; font-weight: 900; }
  .atk span:last-child { font-size: 12.5px; color: #475569; line-height: 1.35; }
  .hb .card { padding: 12px 16px; }
  .hb .card h3 { font-size: 18px; margin-bottom: 8px; }
  .hb .card li { font-size: 14px; line-height: 1.6; }
  .lane2 { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; font-size: 14px; }
  .lane2 .who { flex: none; width: 34px; height: 34px; border-radius: 8px; color: #fff; font-weight: 800; font-size: 16px;
                display: flex; align-items: center; justify-content: center; }
  .lane2 .pill { background: #f3f6fa; border-radius: 8px; padding: 6px 10px; line-height: 1.3; }
  .lane2 .pill.ok { background: var(--teal-l); color: #0b6f63; font-weight: 700; }
  .lane2 .pill.hold { background: var(--amber-l); color: #8a5a00; font-weight: 700; }
  .lane2 .ar, .chain .ar { color: var(--teal); font-weight: 800; flex: none; align-self: center; }
  .chain { display: flex; gap: 6px; }
  .chain > div { flex: 1; background: #f6f8fb; border-top: 3px solid var(--amber); border-radius: 8px; padding: 7px 8px;
                 font-size: 12.5px; line-height: 1.45; color: #475569; }
  .chain > div b { display: block; font-size: 15px; color: var(--navy); margin-bottom: 2px; }
  table.risk th { font-size: 14px; padding: 6px 12px; width: 25%; }
  table.risk td { font-size: 13.5px; padding: 8px 12px; line-height: 1.5; border-right: 1px solid var(--line); }
  table.risk td:last-child { border-right: none; }
  .vs .stat { padding: 12px 14px; }
  .vs .stat .lbl { font-size: 13.5px; margin-top: 0; }
  .load { margin-top: 10px; }
  .dfx .grid2 { gap: 10px; }
  .dfx .card h3 .note b { color: var(--teal); }
  .ld { display: flex; gap: 8px; }
  .ld > div { flex: 1; background: #f6f8fb; border-top: 3px solid var(--navy2); border-radius: 8px; padding: 6px 9px; font-size: 12.5px; line-height: 1.45; color: #475569; }
  .ld > div.bad { border-top-color: var(--red); }
  .ld > div.ok { border-top-color: var(--teal); }
  .ld > div > b:first-child { display: block; font-size: 14px; color: var(--navy); }
  .inv .pain { background: var(--red-l); border-radius: 10px; padding: 8px 16px; font-size: 15px; color: #6b2a2a; margin-bottom: 14px; line-height: 1.5; }
  .inv .pain b, .inv .trust b { margin-right: 10px; }
  .inv .pain b { color: var(--red); }
  .inv .card { padding: 12px 16px; }
  .inv .card h3 { font-size: 19px; margin-bottom: 10px; }
  .inv .anchor { font-family: Consolas, monospace; font-size: 12px; font-weight: 400; color: var(--muted); margin-left: 6px; }
  ol.ks { list-style: none; counter-reset: k; }
  ol.ks li { counter-increment: k; position: relative; padding-left: 30px; font-size: 15px; line-height: 1.6; color: #334155; margin-bottom: 9px; }
  ol.ks li:last-child { margin-bottom: 0; }
  ol.ks li::before { content: counter(k); position: absolute; left: 0; top: 2px; width: 20px; height: 20px; border-radius: 50%;
                     background: var(--teal); color: #fff; font-size: 12px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
  .inv pre.asp { font-size: 13px; padding: 12px 16px; line-height: 1.6; }
  .inv .chat { padding: 12px 14px; font-size: 14.5px; line-height: 1.6; }
  .inv .chat .q { margin-bottom: 8px; padding: 6px 10px; }
  .inv .trust { border-left: 5px solid var(--teal); background: #fff; border-radius: 0 10px 10px 0; padding: 8px 14px; font-size: 14px; line-height: 1.55; color: #334155; }
  .inv .trust b { color: var(--teal); }
  .proof { display: flex; gap: 10px; }
  .proof .pf { flex: 1; background: var(--navy); border-radius: 10px; padding: 8px 12px; }
  .proof .pf .n { font-size: 24px; font-weight: 900; color: #5fe0cf; line-height: 1.2; }
  .proof .pf .t { font-size: 12.5px; color: #dbe6f5; margin-top: 2px; line-height: 1.4; }
  .three { display: flex; gap: 8px; }
  .three span { flex: 1; background: var(--amber-l); border-radius: 8px; padding: 6px 8px; font-size: 13.5px; line-height: 1.45; color: #5c3d00; }
  .axiom { margin-top: 10px; background: var(--navy); color: #dbe6f5; border-radius: 10px; padding: 8px 16px; font-size: 15px; line-height: 1.5;
           display: flex; align-items: center; gap: 6px; }
  .axiom > b:first-child { color: #5fe0cf; }
  .axiom b { color: #fff; }
  .axiom .lg { margin-left: auto; font-size: 12.5px; color: #9fb3cf; white-space: nowrap; }
  .axiom .lg i { display: inline-block; width: 14px; height: 4px; margin-right: 6px; vertical-align: middle; }
  .mini .stat { flex: none; padding: 12px 16px; }
  .mini .stat .num { font-size: 32px; }
  .mini .stat .lbl { font-size: 14px; margin-top: 4px; }
  /* ---------- 分层架构图 ---------- */
  .arch { display: flex; flex-direction: column; gap: 6px; }
  .arch .rw { display: flex; gap: 8px; align-items: stretch; }
  .arch .lb { width: 104px; flex: none; border-radius: 8px; color: #fff; font-weight: 800; font-size: 13.5px;
              display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; line-height: 1.3; }
  .arch .lb small { font-size: 10px; font-weight: 400; opacity: .8; font-family: Consolas, monospace; margin-top: 3px; }
  .arch .c { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px;
             font-size: 13px; line-height: 1.5; color: #334155; }
  .arch .c b { display: block; color: var(--navy); font-size: 13.5px; margin-bottom: 2px; }
  .arch .c.g { flex: 1; }
  .arch .c.g2 { flex: 2; }
  .arch .c.det { border-left: 4px solid var(--teal); }
  .arch .c.llm { border-left: 4px solid var(--amber); }
  .arch .c.own { background: var(--teal-l); border-color: #b6e6df; }
  .arch .c.out { background: #f3f6fa; }
  .arch .deg { border: 1.5px dashed #e28a8a; background: #fff8f8; border-radius: 8px; padding: 7px 14px;
               font-size: 12.5px; line-height: 1.5; color: #6b2a2a; display: flex; align-items: center; gap: 10px; }
  .arch .deg > b { color: var(--red); white-space: nowrap; font-size: 13px; }
  .arch .deg .ch { display: flex; align-items: center; gap: 5px; flex: 1; flex-wrap: wrap; }
  .arch .deg .p { background: #fff; border: 1px solid #f0c4c4; border-radius: 6px; padding: 2px 8px; color: #8a3636; }
  .arch .deg .p.fin { background: var(--red-l); border-color: #e8b0b0; font-weight: 700; }
  .arch .deg .ar { color: #c46a6a; font-weight: 800; }

  /* ---------- 分阶段耗时条 ---------- */
  .bars .brow { display: flex; align-items: center; gap: 10px; margin-bottom: 13px; }
  .bars .nm { width: 52px; flex: none; font-size: 13px; color: var(--muted); text-align: right; }
  .bars .track { flex: 1; height: 44px; background: #eef2f8; border-radius: 6px; display: flex; overflow: hidden; }
  .bars .seg { height: 100%; display: flex; align-items: center; justify-content: center;
               font-size: 12px; color: #fff; font-weight: 700; white-space: nowrap; overflow: hidden; }
  .bars .s1 { background: #8ea3bd; }
  .bars .s2 { background: var(--amber); }
  .bars .s3 { background: var(--teal); }
  .bars .rest { height: 100%; background: #eef2f8; }
  .bars .tot { width: 66px; flex: none; font-size: 17px; font-weight: 900; color: var(--navy); }
  .lgd { font-size: 11.5px; color: var(--muted); margin: 2px 0 0 62px; line-height: 1.5; }
  .lgd i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin: 0 4px 0 12px; vertical-align: -1px; }
  .lgd i.d1 { background: #8ea3bd; }
  .lgd i.d2 { background: var(--amber); }
  .lgd i.d3 { background: var(--teal); }
  .first { margin-top: 16px; }
  .first .fh { font-size: 13.5px; font-weight: 800; color: var(--navy); margin-bottom: 6px; }
  .first .ft { display: flex; height: 36px; border-radius: 6px; overflow: hidden; background: #eef2f8; }
  .first .ft span { display: flex; align-items: center; justify-content: center; font-size: 11.5px; font-weight: 700; color: #fff; }
  .first .ft .on { background: var(--teal); }
  .first .ft .rest { flex: 1; background: #eef2f8; color: #64748b; font-weight: 400; }
  .first .fx { display: flex; justify-content: space-between; font-size: 11.5px; color: #8a97a8; margin-top: 5px; }
  .first .fx .mid { color: var(--teal); font-weight: 700; }
  .bars .tot em { display: block; font-style: normal; font-size: 11.5px; font-weight: 700; color: var(--teal); }

  /* ---------- 并发柱状 ---------- */
  .ch2 { position: relative; height: 196px; margin-top: 14px; border-bottom: 1.5px solid #c9d4e3;
         display: flex; align-items: flex-end; gap: 22px; padding: 0 10px; }
  .ch2 .bar { flex: 1; height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }
  .ch2 .bar .v { font-size: 13px; font-weight: 800; color: var(--navy); margin-bottom: 3px; }
  .ch2 .bar .bx { width: 100%; border-radius: 4px 4px 0 0; background: var(--navy2); }
  .ch2 .bar.last .bx { background: var(--teal); }
  .ch2 .ceil { position: absolute; left: 0; right: 0; border-top: 1.5px dashed var(--red); }
  .ch2 .ceil span { position: absolute; left: 0; top: -17px; font-size: 11.5px; color: var(--red); font-weight: 700; background: #fff; padding: 0 4px; }
  .xax { display: flex; gap: 22px; padding: 4px 10px 0; }
  .xax > div { flex: 1; text-align: center; font-size: 12.5px; color: var(--muted); line-height: 1.4; }
  .xax > div em { display: block; font-style: normal; font-size: 11.5px; color: #8a97a8; }
  .mc { flex: 1; background: #fff; border: 1px solid var(--line); border-top: 3px solid var(--amber);
        border-radius: 8px; padding: 7px 11px; font-size: 12.5px; line-height: 1.45; color: #334155; }
  .mc b { display: block; font-size: 14px; color: var(--navy); margin-bottom: 2px; }

  /* ---------- 评分维度清单 ---------- */
  .crit { border-top: 1.5px solid var(--navy2); }
  .crit .cr { display: flex; gap: 14px; align-items: baseline; padding: 5px 2px; border-bottom: 1px solid var(--line); }
  .crit .dim { flex: none; width: 88px; font-size: 15px; font-weight: 800; color: var(--navy); line-height: 1.3; }
  .crit .dim em { display: block; font-style: normal; font-size: 11px; font-weight: 400; color: var(--muted); }
  .crit .cr p { font-size: 13.5px; line-height: 1.55; color: #334155; }
  .crit .cr p b { color: var(--navy); }

  /* ---------- 收尾：覆盖表 + 落地 ---------- */
  table.cov td { font-size: 13px; padding: 8px 9px; line-height: 1.45; vertical-align: middle; border-right: 1px solid var(--line); }
  table.cov th { font-size: 12.5px; padding: 7px 9px; line-height: 1.5; vertical-align: middle; }
  table.cov td:last-child { border-right: none; text-align: center; }
  table.cov td.dr { font-weight: 800; text-align: center; font-size: 13px; }
  table.cov td.cv { text-align: center; }
  table.cov .tag { font-size: 11px; padding: 1px 7px; white-space: nowrap; }
  table.cov.tight td { padding: 6px 9px; }
  table.cov a { color: inherit; text-decoration: none; border-bottom: 1px dotted #9db0c8; }
  table.cov a:hover { color: var(--teal); }
  .rm { flex: 1; display: flex; flex-direction: column; justify-content: center; background: #fff; border: 1px solid var(--line); border-left: 4px solid var(--teal); border-radius: 8px; padding: 7px 12px; }
  .rm b { display: block; font-size: 14px; color: var(--navy); }
  .rm span { font-size: 12.5px; line-height: 1.45; color: #475569; }
  .endband { position: absolute; left: 0; right: 0; bottom: 0; background: var(--navy); border-radius: 12px;
             padding: 13px 24px; display: flex; align-items: center; gap: 20px; }
  .endband .t { flex: 1; font-size: 18px; line-height: 1.5; color: #dbe6f5; font-weight: 700; }
  .endband .t span { color: #5fe0cf; }
  .endband .t i { font-style: normal; color: #f0a020; }
  .endband .m { flex: none; text-align: right; font-size: 12.5px; color: #9fb3cf; line-height: 1.6; }
  .endband .m b { display: block; font-size: 17px; color: #fff; }
  .notes { display: none; }
  #notes { position: fixed; left: 0; right: 0; bottom: 3px; max-height: 40vh; overflow: auto; z-index: 20; display: none;
           background: rgba(11, 20, 36, .95); color: #dbe6f5; font-size: 15px; line-height: 1.7; padding: 14px 28px; }
  #notes.on { display: block; }
  #notes p + p { margin-top: 6px; }
  #notes b { color: #5fe0cf; }

  /* ---------- DFx 改版新增 ---------- */
  .cover .chips { margin-top: 30px; gap: 10px; }
  .cover .chips .chip { font-size: 16px; padding: 8px 14px; }
  .cover .chips .grp { font-size: 14px; font-weight: 800; color: #5fe0cf; align-self: center; width: 58px; }
  .cover .chips.dfx .grp { color: #f0a020; }
  .cover .chips.dfx .chip { border-color: #8a6a2e; }
  .cover .chips + .chips { margin-top: 12px; }
  .pains .card { padding: 18px 20px; }
  .pains .card h3 { margin-top: 8px; margin-bottom: 6px; }
  .pains .card p { font-size: 16px; line-height: 1.7; min-height: 82px; }
  .pains .pn { display: flex; align-items: center; gap: 12px; margin-top: 14px; padding-top: 14px; border-top: 1px dashed var(--line);
               font-size: 14px; line-height: 1.5; color: #334155; }
  .pains .pn .n { font-size: 40px; font-weight: 900; line-height: 1.1; flex: none; }
  .pano th { font-size: 14px; padding: 8px 10px; }
  .pano td { font-size: 14px; padding: 7px 10px; line-height: 1.45; vertical-align: middle; border-right: 1px solid var(--line); }
  .pano td:last-child { border-right: none; text-align: center; }
  .pano td.dir { font-weight: 800; text-align: center; font-size: 14.5px; }
  .pano td.mut { color: #8a97a8; }
  .pano td.cv { text-align: center; }
  .pano td.cv .tag { font-size: 11.5px; padding: 1px 7px; white-space: nowrap; }
  .pano tr.extra td { background: #f3f6fa; color: #64748b; }
  .ha .card, .sec .card { padding: 12px 16px; }
  .ha .card h3, .sec .card h3 { font-size: 19px; margin-bottom: 10px; }
  .ha .card, .sec .card { padding: 14px 18px; }
  .ckpt { background: var(--navy); color: #fff; border-radius: 8px; padding: 8px 12px; font-size: 15px; font-weight: 700; }
  .ckpt span { font-weight: 400; font-size: 13.5px; color: #9fb3cf; margin-left: 8px; }
  .fl { display: flex; align-items: center; gap: 6px; margin-top: 8px; }
  .fl .nd { flex: 1; text-align: center; background: var(--blue-l); color: var(--navy2); border-radius: 8px; padding: 9px 6px; font-size: 15px; font-weight: 700; }
  .fl .nd.bad { background: var(--red-l); color: var(--red); }
  .fl .ar, .ha .down, .vchain i, .hitl i { color: var(--teal); font-weight: 800; font-style: normal; }
  .ha .down { font-size: 14.5px; margin: 8px 0 8px 4px; }
  .res { display: flex; flex-direction: column; gap: 7px; border-left: 3px solid var(--teal); padding-left: 10px; }
  .res > div { background: #f6f8fb; border-radius: 6px; padding: 7px 10px; font-size: 14.5px; line-height: 1.55; color: #334155; }
  .res > div.fin { background: var(--teal-l); color: #0b6f63; }
  .res b { color: var(--navy); margin-right: 4px; }
  .res .fin b { color: #0b6f63; }
  .ha p.why, .ha p.ev { font-size: 14px; line-height: 1.6; color: #475569; margin-top: 12px; }
  .ha p.ev { color: #64748b; }
  .ha p.ev .mono { font-size: 13px; }
  .vchain { display: flex; flex-direction: column; gap: 3px; }
  .vchain > div { background: #f6f8fb; border-left: 4px solid var(--amber); border-radius: 0 8px 8px 0; padding: 7px 12px; font-size: 14px; line-height: 1.55; color: #475569; }
  .vchain > div.cb { border-left-color: var(--red); }
  .vchain > div.det { border-left-color: var(--teal); background: var(--teal-l); }
  .vchain > div b { color: var(--navy); font-size: 15.5px; margin-right: 8px; }
  .vchain > div .tag { font-style: normal; font-size: 11px; padding: 0 6px; margin-right: 4px; }
  .vchain i { text-align: center; font-size: 14px; line-height: 1.2; }
  .ha .case { margin-top: 12px; background: var(--blue-l); border-radius: 8px; padding: 8px 12px; font-size: 14px; line-height: 1.55; color: #334155; }
  .ha .case > b:first-child, .sec .case > b:first-child { color: var(--navy2); margin-right: 6px; }
  ul.tight { margin-top: 12px; padding-left: 18px; }
  .ha ul.tight li, .sec ul.tight li { font-size: 14.5px; line-height: 1.6; }
  .hitl { display: flex; flex-direction: column; gap: 4px; }
  .hitl .st { background: #f6f8fb; border-radius: 8px; padding: 8px 12px; font-size: 15px; line-height: 1.45; color: #334155; }
  .hitl .st span { display: block; font-size: 13.5px; color: #64748b; }
  .hitl .st.hold { background: var(--amber-l); color: #5c3d00; }
  .hitl .st.hold b { color: #8a5a00; }
  .hitl i { font-size: 14px; padding-left: 14px; line-height: 1.4; }
  .hitl i .mono { color: var(--navy2); font-weight: 700; }
  .hitl .br { display: flex; gap: 6px; }
  .hitl .br > div { flex: 1; border-radius: 8px; padding: 7px 10px; font-size: 13.5px; line-height: 1.45; }
  .hitl .br > div b { display: block; font-size: 15px; }
  .hitl .br .ok { background: var(--teal-l); color: #0b6f63; }
  .hitl .br .no { background: var(--red-l); color: #8a2a2a; }
  .sec table.rk th { font-size: 15px; padding: 9px 12px; }
  .sec table.rk td { font-size: 14.5px; padding: 10px 12px; line-height: 1.55; }
  .perf td { font-size: 15.5px; padding: 11px 14px; line-height: 1.55; }
  .perf th { font-size: 15px; padding: 10px 14px; }
  .perf .proof .pf { padding: 12px 14px; }
  .perf .proof .pf .n { font-size: 30px; }
  .perf .proof .pf .t { font-size: 13.5px; }
  .perf .ld > div { font-size: 15px; padding: 10px 12px; }
  .perf .ld > div > b:first-child { font-size: 16.5px; margin-bottom: 2px; }
  .perf .ld .ar { color: var(--teal); font-weight: 800; align-self: center; }
  .sec .atk .big { font-size: 26px; }
  .sec .atk span:last-child { font-size: 13px; white-space: nowrap; }
  .sec .atk > div { padding: 10px 8px; gap: 6px; justify-content: center; }


  /* ---------- 决赛版：痛点案例、阅读地图、判定流程 ---------- */
  .pains .card { padding: 20px 18px; }
  .pains .card h3 { font-size: 20px; line-height: 1.3; margin-top: 8px; margin-bottom: 2px; }
  .pains .card h3 small { display: block; font-size: 14.5px; font-weight: 400; color: var(--muted); margin-top: 3px; line-height: 1.4; }
  .pains .card p { font-size: 15px; line-height: 1.6; min-height: 0; margin-top: 8px; }
  .pains .card p b { color: var(--navy); margin-right: 4px; }
  .pains .pn { margin-top: 10px; padding-top: 10px; font-size: 13.5px; }
  .pains .pn .n { font-size: 38px; }
  .lane-label small { font-size: 12px; font-weight: 400; opacity: .92; margin-top: 3px; }
  .map { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 14px; color: #334155; }
  .map > b { color: var(--navy); flex: none; }
  .map .to { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 5px 10px; line-height: 1.4; }
  .map .to em { font-style: normal; color: var(--teal); font-weight: 800; margin-left: 4px; }
  .map .sep { flex: none; width: 1px; height: 22px; background: var(--line); margin: 0 4px; }
  .gain { flex: 1; background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 9px 14px; font-size: 14px; line-height: 1.5; color: #334155; }
  .gain b { display: block; color: var(--navy); font-size: 15.5px; margin-bottom: 2px; }
  .gain b em { font-style: normal; color: var(--teal); font-weight: 800; margin-left: 6px; }
  .prob { background: var(--blue-l); border-radius: 10px; padding: 8px 16px; font-size: 15px; color: #1b3a66; margin-bottom: 12px; line-height: 1.5; }
  .prob b { margin-right: 10px; color: var(--navy2); }
  .vflow { display: flex; flex-direction: column; }
  .vflow .nd { background: #f6f8fb; border-radius: 8px; padding: 7px 12px 7px 10px; font-size: 14px; line-height: 1.5; color: #334155;
               display: flex; gap: 10px; align-items: flex-start; }
  .vflow .nd .no { flex: none; width: 22px; height: 22px; border-radius: 50%; background: var(--teal); color: #fff; font-size: 12px;
                   font-weight: 800; display: flex; align-items: center; justify-content: center; margin-top: 2px; }
  .vflow .nd b { color: var(--navy); }
  .vflow .nd .tag { font-size: 12.5px; padding: 0 8px; margin-left: 4px; white-space: nowrap; }
  .vflow > i { text-align: center; color: var(--teal); font-weight: 800; font-size: 13px; line-height: 1.15; font-style: normal; }
  .inv .card h3 { font-size: 18px; margin-bottom: 8px; }
  .inv .card ol.ks li { font-size: 15px; line-height: 1.62; margin-bottom: 10px; }
  .inv .chain > div { font-size: 13.5px; padding: 9px 10px; }
  .inv .chain > div b { font-size: 14.5px; }
  .inv .case { background: var(--blue-l); border-radius: 8px; padding: 8px 12px; font-size: 13.5px; line-height: 1.55; color: #334155; }
  .inv .case > b:first-child { color: var(--navy2); margin-right: 6px; }


  /* ---------- 决赛版第二次改稿：流程步骤、核对示例表、问句卡片 ---------- */
  .steps-v { display: flex; flex-direction: column; gap: 10px; }
  .steps-v .st { display: flex; align-items: center; gap: 14px; background: #f6f8fb; border-radius: 10px; padding: 12px 16px; }
  .steps-v .st .no { flex: none; width: 32px; height: 32px; border-radius: 50%; background: var(--teal); color: #fff; font-size: 15px;
                     font-weight: 800; display: flex; align-items: center; justify-content: center; }
  .steps-v .st.llm .no { background: var(--amber); }
  .steps-v .st.stop .no { background: var(--red); }
  .steps-v .st .t { flex: none; width: 104px; font-size: 19px; font-weight: 800; color: var(--navy); line-height: 1.25; }
  .steps-v .st .d { flex: 1; font-size: 15px; line-height: 1.5; color: #334155; }
  .steps-v .st .who { flex: none; font-size: 12px; padding: 1px 8px; }
  .rule { display: flex; gap: 10px; }
  .rule > div { flex: 1; border-radius: 10px; padding: 12px 14px; font-size: 15px; line-height: 1.5; }
  .rule > div b { display: block; font-size: 17px; margin-bottom: 2px; }
  .rule .yes { background: var(--red-l); color: #6b2a2a; }
  .rule .yes b { color: var(--red); }
  .rule .no { background: var(--teal-l); color: #0b6f63; }
  .rule .no b { color: #0b6f63; }
  table.chk { table-layout: fixed; }
  table.chk th { font-size: 14px; padding: 8px 6px; text-align: center; white-space: nowrap; }
  table.chk th:nth-child(1) { width: 40%; }
  table.chk th:nth-child(2) { width: 14%; }
  table.chk th:nth-child(3) { width: 18%; }
  table.chk th:nth-child(4) { width: 14%; }
  table.chk th:nth-child(5) { width: 14%; }
  table.chk th:first-child { text-align: left; padding-left: 12px; }
  table.chk td { font-size: 14px; padding: 9px 6px; text-align: center; vertical-align: middle; }
  table.chk td:first-child { text-align: left; padding-left: 12px; line-height: 1.4; }
  table.chk .ok { color: #0b6f63; font-weight: 800; }
  table.chk .bad { color: var(--red); font-weight: 800; }
  table.chk .ask { color: #b86e00; font-weight: 800; }
  table.chk .act { font-weight: 800; color: var(--navy); }
  .tiles { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .tiles .tl { background: #f6f8fb; border-radius: 10px; padding: 14px 16px; font-size: 13.5px; line-height: 1.45; color: #475569; }
  .tiles .tl b { display: block; font-size: 17px; color: var(--navy); margin-bottom: 4px; line-height: 1.35; }
  .tiles .tl.wide { grid-column: 1 / -1; }
  .steps-v { gap: 12px; }
  .steps-v .st { padding: 14px 18px; }
  .steps-v .st .t { font-size: 20px; width: 112px; }
  .steps-v .st .d { font-size: 15.5px; }
  .rule > div { padding: 16px 18px; font-size: 16px; }
  .rule > div b { font-size: 18px; }
  .tiles .tl { padding: 18px 18px; font-size: 14.5px; }
  .tiles .tl b { font-size: 18px; }
  .steps-v .st { padding: 22px 18px; }
  table.chk td { padding: 16px 6px; }
  table.chk th { padding: 12px 6px; }

  @media print {
    @page { size: 1280px 720px; margin: 0; }
    html, body { background: #fff; overflow: visible; height: auto; }
    #stage { position: static; transform: none !important; width: 1280px; height: auto; }
    .slide { display: block !important; position: relative; page-break-after: always; break-after: page; }
    #progress, #hint, #notes { display: none !important; }
  }
</style>
</head>
<body>
<div id="stage">

<section class="slide cover">
  <div class="kicker">财经技术大赛 · AGENT DFx 赛道</div>
  <svg class="clock" viewBox="0 0 200 230" aria-hidden="true">
    <circle cx="100" cy="100" r="88" fill="none" stroke="#3f6fa8" stroke-width="3"/>
    <circle cx="100" cy="100" r="70" fill="none" stroke="#2a5288" stroke-width="1.5" stroke-dasharray="4 6"/>
    <line x1="100" y1="100" x2="100" y2="42" stroke="#5fe0cf" stroke-width="6" stroke-linecap="round"/>
    <line x1="100" y1="100" x2="146" y2="118" stroke="#f0a020" stroke-width="6" stroke-linecap="round"/>
    <circle cx="100" cy="100" r="7" fill="#fff"/>
    <text x="100" y="218" fill="#7fa3d1" font-size="12" text-anchor="middle">事件时间 · 生效时间 · 公布时间</text>
  </svg>
  <h1>时序可信的法规 Agent</h1>
  <div class="sub">让税法问答"在时间上可信"<br>准确性 · 性能 · 高可用 · 安全 —— 四个 DFx 方向全覆盖，每项有实测</div>
  <div class="chips">
    <span class="grp">准确性</span>
    <div class="chip">三时间轴判定</div>
    <div class="chip">主张级核验</div>
    <div class="chip">推影响召回</div>
    <div class="chip">数据体检</div>
  </div>
  <div class="chips dfx">
    <span class="grp">DFx</span>
    <div class="chip">断点续跑</div>
    <div class="chip">熔断降级</div>
    <div class="chip">限速</div>
    <div class="chip">HITL 人工审批</div>
    <div class="chip">只读白名单</div>
  </div>
  <div class="meta">参赛团队：<b style="color: #fff;">我的法想税觉队</b>　｜　作品：时序可信的法规 Agent　｜　2026 年 12 月</div>
</section>

<section class="slide pains">
  <div class="kicker">01 背景与痛点 · 数据实证</div>
  <h2>税法问答最容易错的不是"内容"，而是<em>"时间"</em></h2>
  <div class="lead">同一笔业务，发生的日期不同、办理的日期不同，适用的规定就可能不同。下面三个问题都来自法规库的真实数据，对应赛题点名的<b>"知识引用过期"</b>。</div>
  <div class="body" style="top: 170px;">
    <div class="row">
      <div class="card col" style="border-top: 5px solid var(--red);">
        <span class="tag t-red">痛点 ①</span>
        <h3>查错版本<small>用"今天的规定"回答"过去的事"</small></h3>
        <p><span style="display: block;"><b>场景</b>稽查、汇算清缴、审计回看往年账务时，要按业务发生当时的规定判断。</span></p>
        <svg viewBox="0 0 340 148" width="100%" height="140">
          <text x="12" y="20" font-size="12" fill="#1b3a66">旧规定：39 号公告第八条</text>
          <rect x="12" y="26" width="158" height="18" rx="5" fill="#dbe7f6" stroke="#1b3a66"/>
          <text x="176" y="60" font-size="12" fill="#8a5a00">新规定：2025 年第 7 号公告</text>
          <rect x="170" y="66" width="158" height="18" rx="5" fill="#fff4e0" stroke="#f0a020"/>
          <line x1="170" y1="26" x2="170" y2="118" stroke="#f0a020" stroke-width="1.5"/>
          <line x1="84" y1="18" x2="84" y2="118" stroke="#1b3a66" stroke-width="1.2" stroke-dasharray="4 3"/>
          <line x1="292" y1="60" x2="292" y2="118" stroke="#d94848" stroke-width="1.2" stroke-dasharray="4 3"/>
          <rect x="12" y="89" width="156" height="18" fill="#fff"/>
          <text x="12" y="103" font-size="12" font-weight="700" fill="#0b6f63">✔ 应按业务发生时的规定回答</text>
          <rect x="196" y="89" width="132" height="18" fill="#fff"/>
          <text x="328" y="103" text-anchor="end" font-size="12" font-weight="700" fill="#d94848">✘ 按"今天有效"的规定回答</text>
          <line x1="8" y1="118" x2="332" y2="118" stroke="#9aa7b8" stroke-width="1.5"/>
          <circle cx="84" cy="118" r="4.5" fill="#1b3a66"/>
          <circle cx="170" cy="118" r="4.5" fill="#f0a020"/>
          <circle cx="292" cy="118" r="4.5" fill="#d94848"/>
          <text x="84" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="#0f2747">2025-06</text>
          <text x="170" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="#0f2747">2025-09-01</text>
          <text x="292" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="#0f2747">2026-03</text>
          <text x="84" y="146" text-anchor="middle" font-size="11.5" fill="#64748b">申请留抵退税</text>
          <text x="170" y="146" text-anchor="middle" font-size="11.5" fill="#64748b">新规定施行</text>
          <text x="292" y="146" text-anchor="middle" font-size="11.5" fill="#64748b">有人来提问</text>
        </svg>
        <p><span style="display: block;"><b>后果</b>退税金额算错，申报口径与当时的规定不符。</span></p>
        <div class="pn"><span class="n" style="color: #d68400;">5.5%</span><span>法规<b>公布日期晚于生效日期</b>（288 / 5270）：文件 9 月才公布，却要从 1 月 1 日起执行</span></div>
      </div>
      <div class="card col" style="border-top: 5px solid var(--amber);">
        <span class="tag t-amber">痛点 ②</span>
        <h3>引用已废止<small>库里标着"有效"，其实已经废止</small></h3>
        <p><span style="display: block;"><b>场景</b>用户询问"现在该怎么办"，Agent 到法规库里查找依据。</span></p>
        <svg viewBox="0 0 340 148" width="100%" height="140">
          <rect x="4" y="16" width="156" height="62" rx="8" fill="#fff" stroke="#dbe3ee"/>
          <text x="82" y="36" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f2747">法规库里的记录</text>
          <text x="82" y="54" text-anchor="middle" font-size="12" fill="#334155">39 号公告第八条</text>
          <text x="82" y="70" text-anchor="middle" font-size="12" font-weight="700" fill="#0b6f63">状态：现行有效</text>
          <text x="170" y="54" text-anchor="middle" font-size="20" font-weight="800" fill="#d94848">≠</text>
          <rect x="180" y="16" width="156" height="62" rx="8" fill="#fdeaea" stroke="#d94848"/>
          <text x="258" y="36" text-anchor="middle" font-size="12.5" font-weight="700" fill="#d94848">实际情况</text>
          <text x="258" y="54" text-anchor="middle" font-size="11.5" fill="#334155">已被 2025 年第 7 号公告</text>
          <text x="258" y="70" text-anchor="middle" font-size="12" fill="#334155">自 2025-09-01 起废止</text>
          <line x1="170" y1="80" x2="170" y2="98" stroke="#9aa7b8" stroke-width="1.5"/>
          <rect x="16" y="102" width="308" height="38" rx="8" fill="#f6f8fb" stroke="#dbe3ee"/>
          <text x="170" y="126" text-anchor="middle" font-size="12.5" fill="#334155">Agent 引用这条记录作答：引用格式正确，内容已经过期</text>
        </svg>
        <p><span style="display: block;"><b>后果</b>按已经失效的条件准备材料，申请被退回。</span></p>
        <div class="pn"><span class="n" style="color: var(--red);">7/9</span><span>有新法正文为证的 9 条废止关系中，被废止的一方有 <b>7 条在库中仍标"现行有效"</b></span></div>
      </div>
      <div class="card col" style="border-top: 5px solid var(--navy);">
        <span class="tag t-blue">痛点 ③</span>
        <h3>答案静默过期<small>规定变了，之前的回答没有人更新</small></h3>
        <p><span style="display: block;"><b>场景</b>用户早先问过问题，并按得到的答复做了处理；之后新的规定出台。</span></p>
        <svg viewBox="0 0 340 148" width="100%" height="140">
          <defs>
            <marker id="ar23" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
              <path d="M0,0 L10,5 L0,10 z" fill="#9aa7b8"/>
            </marker>
            <marker id="ar23r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
              <path d="M0,0 L10,5 L0,10 z" fill="#d94848"/>
            </marker>
          </defs>
          <rect x="4" y="8" width="98" height="58" rx="8" fill="#fff" stroke="#dbe3ee"/>
          <text x="53" y="27" text-anchor="middle" font-size="12" font-weight="700" fill="#0f2747">2025-08 提问</text>
          <text x="53" y="44" text-anchor="middle" font-size="11.5" fill="#334155">"10 月申请留抵退税</text>
          <text x="53" y="59" text-anchor="middle" font-size="11.5" fill="#334155">要什么条件？"</text>
          <line x1="104" y1="37" x2="116" y2="37" stroke="#9aa7b8" stroke-width="1.5" marker-end="url(#ar23)"/>
          <rect x="120" y="8" width="98" height="58" rx="8" fill="#fff" stroke="#dbe3ee"/>
          <text x="169" y="27" text-anchor="middle" font-size="12" font-weight="700" fill="#0f2747">得到答复</text>
          <text x="169" y="44" text-anchor="middle" font-size="11.5" fill="#334155">"可以按 39 号公告</text>
          <text x="169" y="59" text-anchor="middle" font-size="11.5" fill="#334155">第八条申请"</text>
          <line x1="220" y1="37" x2="232" y2="37" stroke="#9aa7b8" stroke-width="1.5" marker-end="url(#ar23)"/>
          <rect x="236" y="8" width="100" height="58" rx="8" fill="#fff4e0" stroke="#f0a020"/>
          <text x="286" y="27" text-anchor="middle" font-size="12" font-weight="700" fill="#8a5a00">2025-09-01</text>
          <text x="286" y="44" text-anchor="middle" font-size="11.5" fill="#334155">新规定废止了</text>
          <text x="286" y="59" text-anchor="middle" font-size="11.5" fill="#334155">答复所依据的条款</text>
          <line x1="286" y1="68" x2="286" y2="112" stroke="#f0a020" stroke-width="1.5"/>
          <line x1="286" y1="112" x2="226" y2="112" stroke="#f0a020" stroke-width="1.5"/>
          <rect x="120" y="96" width="102" height="32" rx="8" fill="#fdeaea" stroke="#d94848"/>
          <text x="171" y="117" text-anchor="middle" font-size="12" font-weight="700" fill="#d94848">答复已不再成立</text>
          <polyline points="118,112 53,112 53,72" fill="none" stroke="#d94848" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#ar23r)"/>
          <rect x="58" y="92" width="62" height="18" fill="#fff"/>
          <text x="89" y="106" text-anchor="middle" font-size="13" font-weight="700" fill="#d94848">✘ 没有通知</text>
          <text x="53" y="142" text-anchor="middle" font-size="11.5" fill="#64748b">用户仍按旧结论办理</text>
        </svg>
        <p><span style="display: block;"><b>后果</b>用户继续按旧结论办理，没有任何人提醒。</span></p>
        <div class="pn"><span class="n" style="color: var(--navy);">5.9%</span><span>法规变化推送待办的<b>完结率</b>（国内 22.89%、海外 1.63%）</span></div>
      </div>
    </div>
  </div>
  <div class="footer"><span>统计口径：2026-12 只读统计，已剔除测试数据；仅列公开文号，不含法规正文</span><span>2 / 16</span></div>
  <aside class="notes">
    <p><b>讲法（面向不熟悉税务的评委，每张卡片看图讲）</b>：</p>
    <p>痛点①（左图）：横轴是时间。2025 年 6 月企业申请留抵退税，当时适用的是 2019 年第 39 号公告第八条（蓝色一段）。2025 年 9 月 1 日起新规定（2025 年第 7 号公告，橙色一段）施行。到了 2026 年 3 月再有人问"当时申请要满足哪些条件"，应该用蓝色那一段的规定来回答；系统如果按"今天有效"的规定回答，就会套用橙色那一段的新条件，退税金额就算错了。稽查、汇算清缴、审计回看往年账务时，都会遇到这种情况。</p>
    <p>痛点②（中图）：左边是法规库里的记录——39 号公告第八条，状态标着"现行有效"；右边是实际情况——它已经被 2025 年第 7 号公告自 2025 年 9 月 1 日起废止。两边不一致，但 Agent 检索到的是左边这条记录，引用它来回答"现在申请要什么条件"，引用格式完全正确，内容却是过期的。</p>
    <p>痛点③（右图）：2025 年 8 月用户问"10 月申请留抵退税需要什么条件"，系统答复"可以按 39 号公告第八条申请"。9 月 1 日新规定废止了这条依据，这份答复不再成立；但没有机制回头通知这位用户（图中打叉的虚线），用户仍按旧结论办理。现在的一般做法是把"法规已变更"推送给很多人，由每个人自己判断是否与自己有关，所以推送待办的完结率只有 5.9%。</p>
    <p><b>行业研究（本页没有展开）</b>：赛题列出的第一个典型问题就是"知识引用过期"。斯坦福 RegLab 的研究（Magesh 等，2024；刊于 Journal of Empirical Legal Studies，2025）显示，主流专业法律 AI 工具仍有约 17%~33% 的回答存在幻觉，引用已失效的法律是典型形态之一。</p>
    <p><b>7/9 的口径</b>：uat 有效的废止 / 部分废止关系 49 条 → 两侧正文都在库的 22 条 → 新法正文能证实的 9 条 → 其中 7 条被废止方仍标"现行有效"且无失效日。另外 13/22 条关系本身在新法正文中找不到依据（关系表错配）。旧口径"20/24"未做正文核验，已作废，不要再引用。</p>
    <p><b>被问"为什么通用 RAG 解决不了"</b>：检索与有效性判断一律以"今天"为准；条文版本号是编辑流水，各版本生效日相同；废止关系已登记但状态字段未同步；引用校验只查"条款号存在"；法规变更与历史答案没有关联。</p>
    <p><b>条款级的例子（本页没有展开，第 8 页会讲）</b>：税务总局公告 2021 年第 28 号整体 2021-09-13 起施行，但部分条款自 2021-01-01 起执行，文件级的日期字段表达不了这种情况。</p>
  </aside>
</section>

<section class="slide">
  <div class="kicker">02 技术方案 · 核心机制</div>
  <h2>三个阶段，对应三个痛点：<em>回答前查对版本 · 回答中核对结论 · 回答后跟踪变化</em></h2>
  <div class="body" style="top: 136px;">
    <div style="display: flex; flex-direction: column; gap: 10px;">
      <div class="lane">
        <div class="lane-label" style="background: var(--navy2);">回答前<small>该查哪一版 · 对应痛点 ①</small><em class="mw">TemporalGrounding</em></div>
        <div class="box llm"><b>取出日期（模型）</b>从问题里找出业务发生的日期和办理的日期</div>
        <div class="arrow">→</div>
        <div class="box det"><b>判定适用版本（规则引擎）</b>按三个时间轴判断哪一版规定有效，并给出推导依据</div>
        <div class="arrow">→</div>
        <div class="box det"><b>检查依据、交给模型</b>先检查相关法规数据有没有问题，再把判定结果和提示一并交给模型</div>
      </div>
      <div class="lane">
        <div class="lane-label" style="background: var(--teal);">回答中<small>结论是否成立 · 对应痛点 ②</small><em class="mw">AnswerGate</em></div>
        <div class="box llm"><b>写出结论（模型）</b>每条结论都附上引用的条款和原文</div>
        <div class="arrow">→</div>
        <div class="box det"><b>逐条核对（规则）</b>引文与原文一致；所引条款在当时有效；结论与判定不矛盾</div>
        <div class="arrow">→</div>
        <div class="box det"><b>不通过的处理</b>改写后重新核对；仍然不通过，就撤回这条结论</div>
      </div>
      <div class="lane">
        <div class="lane-label" style="background: #b86e00;">回答后<small>结论还算不算数 · 对应痛点 ③</small><em class="mw">Lineage</em></div>
        <div class="box det"><b>记下依据（规则）</b>记下每条结论依据了哪些条款和当时的日期</div>
        <div class="arrow">→</div>
        <div class="box det"><b>重新判定</b>新规定入库后，按当时的时间要素再判定一次</div>
        <div class="arrow">→</div>
        <div class="box det"><b>精准通知</b>只通知结论真正变化的人，并说明受哪份公告哪一条影响</div>
      </div>
    </div>
    <div class="map" style="margin-top: 14px;">
      <b>后文对照</b>
      <span class="to">回答前<em>第 5 页</em></span>
      <span class="to">回答中<em>第 6 页</em></span>
      <span class="to">回答后<em>第 7 页</em></span>
      <span class="to">数据检查<em>第 8 页</em></span>
      <span class="to">效果评测<em>第 9 页</em></span>
      <span class="sep"></span>
      <span class="to">性能<em>第 10 页</em></span>
      <span class="to">高可用<em>第 11 页</em></span>
      <span class="to">安全<em>第 12 页</em></span>
    </div>
    <div class="axiom" style="margin-top: 12px;">
      <b>贯穿三个阶段的原则："用哪一版"不交给模型</b><span>模型负责理解和表达；判定、核对、比对由确定性程序完成</span>
      <span class="lg"><i style="background: var(--amber);"></i>模型　<i style="background: var(--teal);"></i>确定性程序</span>
    </div>
    <div class="row" style="margin-top: 12px; gap: 12px;">
      <div class="gain"><b>性能<em>第 10 页</em></b>只有存在时间风险的结论才请模型复核，模型调用更少</div>
      <div class="gain"><b>高可用<em>第 11 页</em></b>模型不可用时，版本判定照常给出</div>
      <div class="gain"><b>安全<em>第 12 页</em></b>判定由程序完成，模型无法改写；写操作须经人工批准</div>
    </div>
  </div>
  <div class="footer"><span>三个阶段对应三个自研中间件：TemporalGrounding · AnswerGate · Lineage</span><span>3 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：这一页是全篇的地图。上一页的三个痛点，分别由回答前、回答中、回答后三个阶段解决：回答前解决"查错版本"，回答中解决"引用已废止"，回答后解决"答案静默过期"。第 5 到第 9 页依次展开这三个阶段和数据检查，并给出评测结果。</p>
    <p><b>如何过渡到 DFx</b>：三个阶段贯穿同一个原则——"用哪一版"不交给模型，模型只负责理解和表达。这个原则同时带来性能、高可用、安全三方面的收益，第 10 到第 12 页分别给出实测。</p>
    <p><b>评委追问实现时</b>：时间要素在 Agent 中是模型调用工具时给出的参数；每次调用模型前，TemporalGrounding 都会把引擎结论和体检提示重新写入上下文。</p>
  </aside>
</section>

<section class="slide">
  <div class="kicker">02 技术方案 · 工程架构</div>
  <h2>同一个内核、两种形态：<em>core 纯函数不碰 IO</em>，依赖只能向下</h2>
  <div class="body" style="top: 138px;">
    <div class="arch">
      <div class="rw">
        <div class="lb" style="background: #0f2747;">入口<small>UI / API</small></div>
        <div class="c g"><b>Streamlit 演示界面</b>时态问答 · 时点视图 · 新法规影响评估 · 数据体检 · DFx 面板</div>
        <div class="c g"><b>MCP 只读服务</b>时点可信的检索 + 适用判定，只读、不调模型，供其他产品直接复用</div>
      </div>
      <div class="rw">
        <div class="lb" style="background: var(--navy2);">编排<small>deepagents</small></div>
        <div class="c g llm"><b>agent 演示形态</b>工具循环 + 中间件链，回答可追溯到每次工具与模型调用</div>
        <div class="c g llm"><b>pipeline 评测基线</b>同一份证据服务与答案闸门，48 题一键复现</div>
      </div>
      <div class="rw">
        <div class="lb" style="background: var(--teal);">自研中间件<small>4 件</small></div>
        <div class="c g own"><b>TemporalGrounding</b>每次调模型前重新注入引擎结论与体检告警</div>
        <div class="c g own"><b>AnswerGate</b>主张级核验；未过的定向重写，仍不过则撤回</div>
        <div class="c g own"><b>Lineage</b>登记"结论 → 条款@时点"，依赖变化时增量失效</div>
        <div class="c g own"><b>CircuitBreaker</b>连续失败 3 次断开 60s，期间直走备用模型</div>
      </div>
      <div class="rw">
        <div class="lb" style="background: #1b3a66;">services</div>
        <div class="c g"><b>证据检索</b>BM25 + 模糊匹配 + 分词，召回条款级证据并编号</div>
        <div class="c g"><b>答案闸门</b>机械核验覆盖全部主张，语义核验只给有风险的主张</div>
        <div class="c g"><b>血缘召回</b>反查依赖答案，按各自时间要素双时点重判</div>
        <div class="c g"><b>会话 / 工单</b>会话归属校验 403；工单只入库，不直接改法规库</div>
      </div>
      <div class="rw">
        <div class="lb" style="background: #0b6f63;">core<small>纯函数</small></div>
        <div class="c g det"><b>三时间轴判定</b>有效时间 × 公布时间；8 种判定，缺日期不臆断</div>
        <div class="c g det"><b>时态体检</b>字段 · 状态×关系 · 元数据×正文 · 条款×文件</div>
        <div class="c g det"><b>主张核验</b>证据存在 · 引文一致 · 时点可用 · 立场一致</div>
        <div class="c g det"><b>关系遍历</b>修订 / 废止 / 过渡条款，只认有正文依据的关系</div>
      </div>
      <div class="rw">
        <div class="lb" style="background: #475569;">存储 · 外部</div>
        <div class="c g2 out"><b>SQLite 运行库</b>检查点 · 血缘 · 工单 · 会话；生产换 eurekax OpenGaussSaver</div>
        <div class="c g2 out"><b>法规库只读快照</b>456 部 / 5,928 条；只读白名单，查询可审计</div>
        <div class="c g out"><b>模型端点（内网）</b>GLM-5.2 主、DeepSeek-V4.1 备；换模型只改配置，接口不变</div>
      </div>
      <div class="deg">
        <b>故障路径</b>
        <div class="ch">
          <span class="p">重试 429 / 超时</span><span class="ar">→</span>
          <span class="p">熔断 3 次 / 60s</span><span class="ar">→</span>
          <span class="p">备用模型 GLM-5.2 → DeepSeek</span><span class="ar">→</span>
          <span class="p fin">确定性兜底：规则判定 + 证据，标注请人工复核</span>
        </div>
      </div>
    </div>
    <p class="note" style="margin-top: 6px;">生产环境差异：检查点换 OpenGaussSaver、会话走网关鉴权、法规库走历史版本接口；仓库零凭据，无内网包也能演示核心能力（Phoenix 本机离线埋点）。</p>
  </div>
  <div class="footer"><span>core 不做 IO、不调模型：同样输入永远同样输出，判定 / 核验 / 体检全部可单元测试</span><span>4 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：这一页是工程形态，不重复上一页的业务流程。自上而下：入口有两个——演示界面和 MCP 只读服务；编排有两种——agent 演示形态与 pipeline 评测基线，两者共用下面同一份证据服务和答案闸门，所以口径天然一致；中间层是自研的 4 个中间件；services 是装配；core 是纯函数，不做 IO、不调模型；最下面是存储和外部依赖。依赖只能自上而下，core 可以脱离数据库和模型单独测试。</p>
    <p><b>被问"为什么不是一张大图"</b>：架构图的价值在依赖方向和信息流，不在节点数量。外部依赖单独标出来，是想说明哪些是我们能控制的、哪些必须降级兜底——底部红框就是故障路径。</p>
    <p><b>口径</b>：确定性兜底的完整链在流水线形态实现；agent 形态在备用模型也不可用时会报错，如实说明。</p>
  </aside>
</section>
<section class="slide inv">
  <div class="kicker">回答前 · 该查哪一版（准确性 ①）</div>
  <h2>先看三个时间，再判断<em>哪一版规定有效</em></h2>
  <div class="body" style="top: 126px;">
    <div class="prob"><b>要解决的问题</b>通用系统只按"今天"判断规定是否有效。税法问题要按业务发生、办理的日期来判断，还要看规定在当时是否已经公布。</div>
    <div class="row">
      <div class="col" style="flex: 1.05; display: flex; flex-direction: column; gap: 8px;">
        <div class="card" style="padding: 10px 14px;">
          <h3>判定流程</h3>
          <div class="vflow">
            <div class="nd"><span class="no">1</span><span><b>取三个日期</b>　业务发生日 · 办理日 · 公布日</span></div>
            <i>↓</i>
            <div class="nd"><span class="no">2</span><span><b>选定判断用的日期</b>　税率、优惠看业务发生日；申报、申请看办理日</span></div>
            <i>↓</i>
            <div class="nd"><span class="no">3</span><span><b>规定在这一天有效吗</b>　未到生效日<span class="tag t-blue" style="background: #eef1f5; color: #475569;">尚未生效</span>；已失效或已废止<span class="tag t-red">不能作为依据</span></span></div>
            <i>↓</i>
            <div class="nd"><span class="no">4</span><span><b>有过渡安排吗</b>　新规施行前申请已受理<span class="tag t-blue">仍按原规定办理</span></span></div>
            <i>↓</i>
            <div class="nd"><span class="no">5</span><span><b>当时公布了吗</b>　尚未公布<span class="tag t-amber">先按原规定办理，公布后再调整</span>；已公布<span class="tag t-teal">适用</span></span></div>
          </div>
          <p class="note" style="margin-top: 8px;">另有两种结果：公布晚于业务发生日、但早于办理日，属于追溯适用；缺少生效日期的条款判为"无法判定"，不作为依据。</p>
        </div>
      </div>
      <div class="col" style="flex: 0.95; display: flex; flex-direction: column; gap: 8px;">
        <div class="card" style="padding: 10px 14px;">
          <h3>案例：政策公布晚于生效</h3>
          <p style="font-size: 14.5px; line-height: 1.55; margin-bottom: 4px;"><span style="display: block;"><b>问</b>：先进制造业企业 2023 年 7 月 10 日申报 6 月的增值税，能否按进项税额加计 5% 抵减？</span></p>
          <svg viewBox="0 0 520 234" width="100%" height="212">
            <defs>
              <marker id="ar5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
                <path d="M0,0 L10,5 L0,10 z" fill="#9aa7b8"/>
              </marker>
            </defs>
            <rect x="50" y="104" width="302" height="14" rx="7" fill="#fff4e0" stroke="#f0a020"/>
            <rect x="352" y="104" width="148" height="14" rx="7" fill="#e3f6f3" stroke="#0e9f8e"/>
            <text x="201" y="97" text-anchor="middle" font-size="12.5" fill="#8a5a00">有效，但尚未公布</text>
            <text x="426" y="97" text-anchor="middle" font-size="12.5" fill="#0b6f63">有效，且已公布</text>
            <line x1="40" y1="156" x2="502" y2="156" stroke="#9aa7b8" stroke-width="1.5" marker-end="url(#ar5)"/>
            <rect x="205" y="6" width="158" height="70" rx="8" fill="#fdeaea" stroke="#d94848"/>
            <text x="284" y="27" text-anchor="middle" font-size="13.5" font-weight="700" fill="#d94848">7 月 10 日申报时</text>
            <text x="284" y="46" text-anchor="middle" font-size="12.5" fill="#334155">政策尚未公布</text>
            <text x="284" y="65" text-anchor="middle" font-size="12.5" font-weight="700" fill="#334155">按原规定申报</text>
            <line x1="284" y1="76" x2="284" y2="150" stroke="#d94848" stroke-width="1.5" stroke-dasharray="4 4"/>
            <rect x="356" y="6" width="150" height="70" rx="8" fill="#e3f6f3" stroke="#0e9f8e"/>
            <text x="431" y="27" text-anchor="middle" font-size="13.5" font-weight="700" fill="#0b6f63">9 月 3 日公布之后</text>
            <text x="431" y="46" text-anchor="middle" font-size="12.5" fill="#334155">可以追溯适用</text>
            <text x="431" y="65" text-anchor="middle" font-size="12.5" font-weight="700" fill="#334155">补提加计抵减额</text>
            <line x1="431" y1="76" x2="431" y2="102" stroke="#0e9f8e" stroke-width="1.5"/>
            <circle cx="50" cy="156" r="5" fill="#f0a020"/>
            <circle cx="253" cy="156" r="5" fill="#1b3a66"/>
            <circle cx="284" cy="156" r="5" fill="#d94848"/>
            <circle cx="352" cy="156" r="5" fill="#0e9f8e"/>
            <line x1="253" y1="162" x2="253" y2="176" stroke="#c9d4e3" stroke-width="1.5"/>
            <line x1="284" y1="162" x2="284" y2="194" stroke="#c9d4e3" stroke-width="1.5"/>
            <line x1="352" y1="162" x2="352" y2="176" stroke="#c9d4e3" stroke-width="1.5"/>
            <text x="36" y="176" font-size="12.5" font-weight="700" fill="#0f2747">1 月 1 日</text>
            <text x="36" y="192" font-size="12" fill="#64748b">政策开始执行</text>
            <text x="253" y="192" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f2747">6 月</text>
            <text x="253" y="208" text-anchor="middle" font-size="12" fill="#64748b">业务发生</text>
            <text x="284" y="210" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f2747">7 月 10 日</text>
            <text x="284" y="226" text-anchor="middle" font-size="12" fill="#64748b">申报</text>
            <text x="352" y="176" font-size="12.5" font-weight="700" fill="#0f2747">9 月 3 日</text>
            <text x="352" y="192" font-size="12" fill="#64748b">政策公布</text>
          </svg>
          <p class="note" style="margin-top: 2px;"><span style="display: block;">图中即答复的两段：申报当时按原规定申报；公布之后追溯适用，可计提但未计提的加计抵减额一并计提。依据：财政部 税务总局公告 2023 年第 43 号。</span></p>
        </div>
        <div class="trust"><b>判定依据可以逐条核对</b>每个判定都列出所用的日期和规则；同样的输入一定得到同样的结果；缺少生效日期的条款判为"无法判定"，不作为依据。</div>
        <div class="proof">
          <div class="pf"><div class="n">0% → 100%</div><div class="t">办理时尚未公布的题：基线 → 本方案</div></div>
          <div class="pf"><div class="n">97.9% / 100%</div><div class="t">48 题时态正确率：Agent / 流水线</div></div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>规则引擎用 Clingo（ASP）实现，规则见 tempo/core/rules.lp；判定共 8 种：适用、追溯适用、两段式、过渡条款、已废止、已失效、尚未生效、无法判定</span><span>5 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：回答一个问题之前，先判断该用哪一版规定。左边是判定的五步：先从问题里取出三个日期；再选定用哪个日期判断——涉及税率、优惠的，用业务发生日；涉及申报、申请的，用办理日；然后核对规定在这一天是否有效；如果新规施行前申请已经受理、新规又保留了过渡安排，仍按原规定办理；最后核对办理当时规定是否已经公布，没有公布的，先按原规定办理，公布后再追溯调整。</p>
    <p><b>右边的案例</b>：2023 年第 43 号公告自 2023 年 1 月 1 日起执行，但 2023 年 9 月 3 日才公布。企业 7 月 10 日申报 6 月的增值税时，这份公告还不存在，只能按原规定申报；公布之后可以追溯适用，把可计提但未计提的加计抵减额一并计提。只按"今天"判断的系统，这类题全部答错，本方案全部答对。</p>
    <p><b>评委追问实现时</b>：规则是声明式的（Clingo / ASP），法律适用中的"可废止推理"正是 ASP 擅长的问题；每条判定都能追溯到触发它的事实和规则。模型只负责从问题中抽取时间要素，缺失时按规则补全，并把补全假设展示给用户。</p>
    <p>8 种判定：适用、追溯适用、两段式、过渡条款、已废止、已失效、尚未生效、无法判定。其中"两段式"就是流程第 5 步里"办理当时尚未公布"的情况。</p>
  </aside>
</section>

<section class="slide inv">
  <div class="kicker">回答中 · 结论是否成立（准确性 ②）</div>
  <h2>每条结论都要核对：<em>引文属实，条款在当时有效</em></h2>
  <div class="body" style="top: 126px;">
    <div class="prob"><b>要解决的问题</b>常见的引用校验只核对"条款号是否存在"。已经废止的条款，条款号依然存在，这种校验发现不了过期引用。</div>
    <div class="row">
      <div class="col" style="flex: 1.05; display: flex; flex-direction: column; gap: 10px;">
        <div class="card">
          <h3>做法：四步</h3>
          <div class="steps-v">
            <div class="st llm"><span class="no">1</span><span class="t">写结论</span><span class="d">每条结论都附上引用的条款和原文</span><span class="who tag t-amber">模型</span></div>
            <div class="st"><span class="no">2</span><span class="t">逐条核对</span><span class="d">引文属实 · 条款在当时有效 · 与判定一致</span><span class="who tag t-teal">程序</span></div>
            <div class="st"><span class="no">3</span><span class="t">不通过</span><span class="d">带着原因改写，再核对一次</span><span class="who tag t-teal">程序</span></div>
            <div class="st stop"><span class="no">4</span><span class="t">仍不通过</span><span class="d">撤回这条结论，并说明原因</span><span class="who tag t-teal">程序</span></div>
          </div>
        </div>
        <div class="trust"><b>核对由程序完成</b>不依赖模型自评；不通过的结论会被改写或撤回，不会直接放行。</div>
      </div>
      <div class="col" style="flex: 0.95; display: flex; flex-direction: column; gap: 10px;">
        <div class="card" style="padding: 10px 14px;">
          <h3>核对示例</h3>
          <table class="chk">
            <tr><th>结论</th><th>引文<br>属实</th><th>当时<br>有效</th><th>与判定<br>一致</th><th>处理</th></tr>
            <tr><td>1　普通适用</td><td class="ok">✔</td><td class="ok">✔</td><td class="ok">✔</td><td class="act">保留</td></tr>
            <tr><td>2　引用已废止的 2019 年第 39 号公告第八条</td><td class="ok">✔</td><td class="bad">✘</td><td class="ok">✔</td><td class="act">改写</td></tr>
            <tr><td>3　摘录与原文对不上</td><td class="bad">✘</td><td class="ok">✔</td><td class="ok">✔</td><td class="act">改写</td></tr>
            <tr><td>4　所引条款缺少生效日期</td><td class="ok">✔</td><td class="ask">？</td><td class="ok">✔</td><td class="act">不作依据</td></tr>
          </table>
          <p class="note" style="margin-top: 8px;">只有存在时间风险的结论（结论为"不适用"、所引条款不是普通适用、或条款的数据有问题），才会追加一次模型复核。</p>
        </div>
        <div class="proof">
          <div class="pf"><div class="n">25%~33% → 0%</div><div class="t">把过期规定当作现行依据：基线 → 本方案</div></div>
          <div class="pf"><div class="n">100%</div><div class="t">引文与原文一致的比例</div></div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>实现：core/verification.py · services/answer_gate.py；语义复核目前与回答生成使用同一个模型，下一步改用不同的模型交叉复核</span><span>6 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：常见的引用校验只核对条款号是否存在，过期条款的条款号也是存在的。我们的做法分四步：模型写出的每条结论都带着引用的条款和原文；程序逐条核对三项——引文是否属实、所引条款在当时是否有效、结论与规则引擎的判定是否一致；不通过的带着原因改写后重新核对；仍然不通过就撤回，并说明原因。右边的表是一次回答中四条结论的核对结果：第 2 条引用了已经废止的 39 号公告第八条，被改写；第 4 条所引条款缺少生效日期，不能作为依据。</p>
    <p><b>口径</b>：引文属实是去掉标点后做子串匹配，容忍极小的差异（模糊匹配阈值 92），不是逐字比对。只有存在时间风险的结论才追加模型语义复核。复核阶段如果模型不可用，需要复核的结论一律不采用（失败即关闭）。当前语义复核与回答生成使用同一个模型，改用不同模型交叉复核是下一步。</p>
  </aside>
</section>

<section class="slide inv">
  <div class="kicker">回答后 · 结论还算不算数（准确性 ③）</div>
  <h2>规定变化后，<em>只通知结论真正变化的人</em></h2>
  <div class="body" style="top: 126px;">
    <div class="prob"><b>要解决的问题</b>规定变化后，常见的做法是推送"某法规已变更"，影响了哪些答复要靠人自己判断。这类推送待办的完结率只有 5.9%。</div>
    <div class="row">
      <div class="col" style="flex: 1.05; display: flex; flex-direction: column; gap: 10px;">
        <div class="card">
          <h3>做法：三步</h3>
          <div class="steps-v">
            <div class="st"><span class="no">1</span><span class="t">记下依据</span><span class="d">记下每条结论依据的条款和当时的日期</span><span class="who tag t-teal">程序</span></div>
            <div class="st"><span class="no">2</span><span class="t">重新判定</span><span class="d">新规定入库前后，各判定一次</span><span class="who tag t-teal">程序</span></div>
            <div class="st"><span class="no">3</span><span class="t">通知</span><span class="d">只通知结论变化的答复，并写明原因</span><span class="who tag t-teal">程序</span></div>
          </div>
        </div>
        <div class="rule">
          <div class="yes"><b>结论变了 → 通知</b>写明受哪份公告哪一条影响、结论从什么变成什么</div>
          <div class="no"><b>结论没变 → 不打扰</b>例如申请在废止前已受理，按过渡安排仍适用原规定</div>
        </div>
        <div class="trust"><b>比对由程序完成</b>登记、查找、重新判定都不调用模型。</div>
      </div>
      <div class="col" style="flex: 0.95; display: flex; flex-direction: column; gap: 10px;">
        <div class="card" style="padding: 10px 12px;">
          <svg viewBox="0 0 560 240" width="100%" height="236">
            <defs>
              <marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
                <path d="M0,0 L10,5 L0,10 z" fill="#0e9f8e"/>
              </marker>
              <marker id="arg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
                <path d="M0,0 L10,5 L0,10 z" fill="#b8c4d4"/>
              </marker>
            </defs>
            <rect x="10" y="10" width="200" height="66" rx="10" fill="#fdeaea" stroke="#d94848"/>
            <text x="110" y="35" text-anchor="middle" font-size="15" font-weight="700" fill="#d94848">新规定入库</text>
            <text x="110" y="58" text-anchor="middle" font-size="12.5" fill="#334155">2025 年第 7 号公告</text>
            <line x1="110" y1="76" x2="110" y2="100" stroke="#0e9f8e" stroke-width="2.5" marker-end="url(#ar)"/>
            <rect x="10" y="102" width="200" height="52" rx="10" fill="#fff" stroke="#dbe3ee"/>
            <text x="110" y="125" text-anchor="middle" font-size="14" font-weight="700" fill="#0f2747">废止了 2019 年第 39 号第八条</text>
            <text x="110" y="144" text-anchor="middle" font-size="12" fill="#64748b">据此反查依赖它的历史答复</text>
            <line x1="110" y1="154" x2="110" y2="178" stroke="#0e9f8e" stroke-width="2.5" marker-end="url(#ar)"/>
            <rect x="10" y="180" width="200" height="52" rx="10" fill="#fff" stroke="#dbe3ee"/>
            <text x="110" y="203" text-anchor="middle" font-size="14" font-weight="700" fill="#0f2747">相关的历史答复 2 条</text>
            <text x="110" y="222" text-anchor="middle" font-size="12" fill="#64748b">按各自当时的时间要素重新判定</text>
            <rect x="285" y="40" width="265" height="88" rx="10" fill="#e3f6f3" stroke="#0e9f8e"/>
            <text x="417" y="66" text-anchor="middle" font-size="14" font-weight="700" fill="#0f2747">"计划 10 月申请留抵退税"</text>
            <text x="417" y="90" text-anchor="middle" font-size="13" fill="#334155">结论：适用 → <tspan fill="#d94848" font-weight="700">已废止</tspan></text>
            <text x="417" y="114" text-anchor="middle" font-size="13" font-weight="700" fill="#0e9f8e">通知提问人</text>
            <rect x="285" y="146" width="265" height="88" rx="10" fill="#f6f8fb" stroke="#dbe3ee"/>
            <text x="417" y="172" text-anchor="middle" font-size="14" font-weight="700" fill="#64748b">"6 月已经申请"</text>
            <text x="417" y="196" text-anchor="middle" font-size="13" fill="#64748b">废止前已受理，按过渡安排仍适用原规定</text>
            <text x="417" y="220" text-anchor="middle" font-size="13" fill="#9aa7b8">结论不变，不打扰</text>
            <line x1="210" y1="200" x2="283" y2="90" stroke="#0e9f8e" stroke-width="2" marker-end="url(#ar)"/>
            <line x1="210" y1="208" x2="283" y2="190" stroke="#b8c4d4" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#arg)"/>
          </svg>
        </div>
        <div class="proof">
          <div class="pf"><div class="n" style="color: var(--red);">5.9%</div><div class="t">法规变化推送待办的完结率</div></div>
          <div class="pf"><div class="n">2 → 1</div><div class="t">相关的 2 条答复只通知 1 条</div></div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>实现：tempo/services/lineage.py；右图为 Demo 场景的实际输出（历史答复为预置样例）；界面中已做成四步向导，通知内容经人工确认后才登记</span><span>7 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：做法分三步：每条通过核对的结论，记下它依据了哪些条款和当时的日期；新规定入库后，对相关的每条历史答复，按它当时的日期在入库前后各判定一次；判定变了的才通知，并写明原因。右边是 Demo 的实际结果：两条相关的历史答复，"计划 10 月申请"的那条结论从适用变成已废止，通知提问人；"6 月已经申请"的那条，申请在废止前已受理，按过渡安排仍适用原规定，结论不变，不打扰。</p>
    <p><b>人机协同</b>：界面里这一步做成了四步向导（选择法规、影响分析、通知内容、完成）。影响分析只读取和判定，不修改任何记录；通知内容由规则引擎生成草稿，经人工确认或修改之后才登记。</p>
    <p><b>生产化</b>：Demo 用血缘表加规则引擎重新判定；Graphiti 双时态图已限时验证（确定性写入、按时点查询、不调用 LLM），没有合入。</p>
  </aside>
</section>

<section class="slide inv">
  <div class="kicker">回答前 · 先检查依据的数据质量（准确性 ④）</div>
  <h2>Agent 从数据的"使用者"变成<em>"质检员"</em></h2>
  <div class="body" style="top: 126px;">
    <div class="prob"><b>要解决的问题</b>法规库里的数据本身也有时间上的错误：已废止却仍标"现行有效"、日期前后矛盾、废止关系登记错。直接使用这些数据，判定再严谨也会出错。</div>
    <div class="row">
      <div class="col" style="flex: 1.05; display: flex; flex-direction: column; gap: 10px;">
        <div class="card">
          <h3>回答之前，先做五项检查</h3>
          <div class="tiles">
            <div class="tl"><b>日期合理吗？</b>公布日、生效日、失效日的先后顺序</div>
            <div class="tl"><b>已废止的，还标着有效吗？</b>状态与废止关系是否一致</div>
            <div class="tl"><b>登记的日期与正文一致吗？</b>与正文中"自某日起施行"比对</div>
            <div class="tl"><b>条款与整部文件一致吗？</b>条款的执行日期是否不同于整部文件</div>
            <div class="tl wide"><b>废止关系本身有依据吗？</b>新规定的正文里找不到旧规定的，这条关系不参与判定</div>
          </div>
        </div>
        <div class="trust"><b>只提示，不擅自修改</b>检查规则确定、结果可复现；发现问题只生成工单，修改法规库须经人工批准。</div>
      </div>
      <div class="col" style="flex: 0.95; display: flex; flex-direction: column; gap: 10px;">
        <div class="chat">
          <div class="q"><b>实例</b>：税务总局公告 2021 年第 28 号</div>
          <div class="a">
            整部文件的施行日期是 <b>2021-09-13</b>，<br>
            其中部分条款却<b>自 2021-01-01 起执行</b>。<br>
            <span class="hl">两个日期对不上</span>，系统提示人工复核。
          </div>
        </div>
        <div class="card" style="padding: 12px 16px; border-top: 4px solid var(--amber);">
          <h3 style="font-size: 17px; margin-bottom: 8px;">发现问题的数据，<em style="font-style: normal; color: var(--red);">不改动判定</em>，只做三件事</h3>
          <div class="three">
            <span>① 相关结论<b>追加复核</b></span>
            <span>② 回答中提示<b>"库中状态存疑"</b></span>
            <span>③ 生成工单，<b>人工批准后写入</b></span>
          </div>
        </div>
        <div class="proof">
          <div class="pf"><div class="n" style="color: var(--red);">316 条</div><div class="t">全库查出的高危问题，涉及 34 部法规</div></div>
          <div class="pf"><div class="n" style="color: var(--red);">7/9 · 13/22</div><div class="t">已废止仍标现行 · 废止关系核对不符</div></div>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>实现：tempo/core/health.py；判定仍按整部文件的日期，按条款日期判定是下一步的工作；体检结果经人工批准后，以工单的形式回流法规库</span><span>8 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：第 5 页的判定再准确，也只能"正确地使用数据"。法规库里的数据本身有时间上的错误，所以回答之前先做五项检查：日期是否合理；已废止的是否仍标着有效；登记的日期与正文是否一致；条款与整部文件是否一致；废止关系本身在新规定正文里有没有依据。右边是一个真实的例子：税务总局公告 2021 年第 28 号整部文件 9 月 13 日施行，其中部分条款却从 1 月 1 日起执行，两个日期对不上，系统会提示人工复核。</p>
    <p><b>口径</b>：体检<b>不改变判定</b>。发现高危问题时只做三件事：相关结论追加语义复核、回答中提示"库中状态存疑"、生成工单（经人工批准后才写入）。7/9：有正文依据的废止关系中，被废止方仍标"现行有效"的比例；13/22：关系表可核验的 22 条中，13 条新法正文无依据。</p>
  </aside>
</section>

<section class="slide eval">
  <div class="kicker">03 准确性 · 效果评估（48 题五组对照，2026-12-01 实测）</div>
  <h2>两段式：基线全部 0% → <em>100%</em>；"过期当现行" <em>降为 0</em></h2>
  <div class="lead">题目由真实法规的日期与<b>有正文依据的</b>废止关系自动生成，标准答案机械导出；生成 50 题，剔除 2 道缺陷题后按 48 题计。题型的<b>两段式</b>指：行动当时规定尚未公布，当时只能按旧规回答，公布后追溯调整。</div>
  <div class="body" style="top: 196px;">
    <div class="row">
      <div class="col" style="flex: 1.3;">
        <table>
          <tr><th style="width: 27%;">指标</th><th>A 裸 GLM</th><th>B 现行 RAG</th><th>C P0 基线</th><th style="background: var(--teal);">D 流水线</th><th style="background: var(--teal);">E Agent</th></tr>
          <tr><td><b>时态正确率</b> ↑</td><td>60.4%</td><td>68.8%</td><td>56.2%</td><td class="d">100%</td><td class="d">97.9%</td></tr>
          <tr><td><b>过期规定当现行</b> ↓</td><td>31.2%</td><td>25.0%</td><td>33.3%</td><td class="d">0%</td><td class="d">0%</td></tr>
          <tr><td>过期引用率 ↓ <span class="m">机械</span></td><td>—</td><td>29.2%</td><td>14.6%</td><td class="d">0%</td><td class="d">0%</td></tr>
          <tr><td>引文一致率 ↑ <span class="m">机械</span></td><td>—</td><td>97.3%</td><td>100%</td><td>100%</td><td>100%</td></tr>
          <tr><td>目标条款召回率</td><td>—</td><td>54.2%</td><td>91.7%</td><td>87.5%</td><td>93.8%</td></tr>
          <tr><td>平均耗时 / LLM 调用</td><td>7.5s / 1</td><td>13.1s / 2</td><td>16.3s / 2</td><td>31.1s / 4.7</td><td>37.1s / 5.1</td></tr>
        </table>
        <p class="note" style="margin-top: 6px;">C = 元数据时点过滤 + 引用门。正确率由 GLM-5.2 主裁、DeepSeek-V4.1 独立复核，一致率 95.6%，11 条分歧人工裁定；标"机械"的为纯程序判定。</p>
        <div class="row" style="margin-top: 10px; gap: 12px;">
          <div class="callout" style="flex: 1; font-size: 14.5px;"><b>两段式</b>是所有基线的盲区，引入"可知时间轴"后才能答对</div>
          <div class="callout red" style="flex: 1; font-size: 14.5px;">只做元数据时点过滤（C）在<b>已废止</b>题上仅 50%：状态没同步，过滤反而给了模型虚假的确定感</div>
        </div>
      </div>
      <div class="col" style="flex: 0.8; display: flex; flex-direction: column; gap: 12px;">
        <table class="bytype">
          <tr><th>分题型 %</th><th>A</th><th>B</th><th>C</th><th style="background: var(--teal);">D</th><th style="background: var(--teal);">E</th></tr>
          <tr><td>已废止</td><td>58.3</td><td>66.7</td><td>50.0</td><td class="d">100</td><td class="d">100</td></tr>
          <tr><td>已到期</td><td>66.7</td><td>100</td><td>44.4</td><td class="d">100</td><td class="d">100</td></tr>
          <tr class="hot"><td><b>两段式</b></td><td>0</td><td>0</td><td>0</td><td class="d">100</td><td class="d">100</td></tr>
          <tr><td>追溯适用</td><td>100</td><td>83.3</td><td>100</td><td>100</td><td>100</td></tr>
          <tr><td>正常对照</td><td>90.9</td><td>100</td><td>100</td><td>100</td><td>90.9</td></tr>
        </table>
        <div class="card" style="padding: 12px 16px; border-left: 4px solid var(--amber);">
          <h3 style="font-size: 16px; margin-bottom: 4px;">如实说明</h3>
          <ul class="lim">
            <li>100% 读作<b>"在给定数据上没有出错"</b>：标准答案与引擎同源于日期 / 关系数据</li>
            <li>E 唯一失误：检索 4 轮未找到目标文件、空答；已改为明确告知"未检索到依据"</li>
            <li>耗时约基线 2~3 倍，来自核验与重写的额外 LLM 调用</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>复现：python -m tempo eval gen / run / audit / score，明细逐题留档</span><span>9 / 16</span></div>
  <aside class="notes">
    <p><b>可以讲的结论</b>：① 两段式是所有基线的盲区（全 0%），只有区分公布日与行动日才能答对，这是最硬的区分点；② 只靠元数据时点过滤（C）在已废止题上反而更差（50%）；③ 完整方案没有一次把过期规定当现行依据（机械与裁判判定都是 0%），正常题也没有过度拒答；④ Agent 召回最高（93.8%，多轮换词检索），代价是多约 6 秒。</p>
    <p><b>必须如实说明的局限</b>：</p>
    <p>1. 标准答案与系统用同一份日期与关系数据：证明"引擎正确使用了数据"，不证明"数据本身正确"。本次评测就发现 1 道因过渡条款导致的标准答案错误。100% 只表示在给定数据上没有出错。</p>
    <p>2. 隐式替代识别不了：如增值税法施行后，2019 年第 39 号中按暂行条例做的税率调整实际已被替代，但没有文件明文废止，关系图里没有这条边。后续方向：上位法替代推理。</p>
    <p>3. 样本 48 题；题目由 LLM 依据条文改写，时间信息由脚本给定。</p>
    <p>4. 裁判为 GLM 系列模型，两模型一致率 95.6%，分歧已人工裁定；建议再独立抽查 10~20 题。</p>
    <p>5. 评测后修了一处核验误杀（引用新法的废止条款说明旧规定不再适用，属正当依据），只会减少误撤回，不影响时态正确率；评测记录对应修复前的代码。</p>
    <p>6. 耗时：流水线约 31 秒、Agent 约 37 秒，约为基线 2~3 倍；端点限流每分钟 40 次，并发高时需排队。</p>
    <p>7. 流水线只抽取一次检索词，同一题多次运行命中会波动（如一道两段式题用 v2 基线代码重跑两次，一次命中一次未命中）。Agent 多轮换词检索能缓解，这也是"为什么做成 Agent"的实证。</p>
    <p>8. v2 评测时 Agent 的系统提示词并未生效（v3 已修复），E 组 97.9% 是在 deepagents 默认提示词 + 我们的中间件约束下取得的。修复后 10 题冒烟 10/10，但尚未完整重评。</p>
    <p><b>严谨性（原单独一页，已并入）</b>：60 条修订 / 废止关系逐条人工审计；关系表可核验的 22 条中 13 条新法正文无依据，只出复核工单、不进判定；"除……以外，其他一律废止"误读、同号不同机关错配、款项级当整条废止、修订文本沿用原始施行日均已修进规则并固化为回归用例。双裁判一致率 95.6%，11 条分歧逐条人工裁定；剔除 2 题。尚不能识别隐式替代，是下一步方向。</p>
    <p><b>讲法</b>：这一页回答"你的 100% 可信吗"。我们先怀疑数据：60 条关系逐条人工审计，发现解析器的几类问题和法规库关系表本身的错配；错配不悄悄改，而是生成工单回流。</p>
    <p>另有 130 部法规正文混入样式代码，清洗时去掉。</p>
    <p>剔除的 2 题：一道标准答案错误（财税〔2018〕84 号第五条有过渡条款，Agent 答对了）；一道未给地区，不存在唯一答案。</p>
    <p>裁判：主裁 GLM-5.2、复核 DeepSeek-V4.1 独立重判全部 250 条记录；空答案一律判不正确。</p>
    <p><b>检索模型评估</b>（48 题 hit@8，未合入）：BM25 91.7%，bge-m3 向量 100%，混合 RRF 95.8%，加 rerank 无增益且 CPU 上 24 条约 20 秒，不引入。是否上 bge-m3 取决于评审环境能否部署向量服务。</p>
  </aside>
</section>

<section class="slide dense perf">
  <div class="kicker">04 DFx · 性能</div>
  <h2>只在有风险处花模型调用；高峰时<em>排队变慢，而不是报错</em></h2>
  <div class="body" style="top: 134px; display: flex; flex-direction: column; gap: 12px;">
    <div class="row" style="gap: 10px;">
      <div class="mc"><b>分级核验</b>机械检查覆盖全部主张，模型只复核有时态风险的主张</div>
      <div class="mc"><b>首屏先出</b>时态判定完成即展示，生成与核验在后（流水线形态）</div>
      <div class="mc"><b>往返收束</b>工具 ≤ 6 次、模型 ≤ 10 次后收束，防反复检索</div>
      <div class="mc"><b>客户端限速</b>按每分钟配额的 90% 本地排队，不去撞端点</div>
    </div>
    <div class="row" style="flex: 1; gap: 12px;">
      <div class="card" style="flex: 1.16; padding: 14px 18px; display: flex; flex-direction: column; justify-content: space-between;">
        <h3 style="font-size: 18px;">分阶段耗时 <span class="note">n=20 同一批题，单位秒</span></h3>
        <div class="bars" style="margin-top: 14px;">
          <div class="brow">
            <div class="nm">基线</div>
            <div class="track">
              <div class="seg s1" style="width: 17.9%;">抽取 5.8</div>
              <div class="seg s2" style="width: 28.4%;">生成 9.2</div>
              <div class="seg s3" style="width: 53.7%;">核验 17.4</div>
            </div>
            <div class="tot">32.4s</div>
          </div>
          <div class="brow">
            <div class="nm">优化后</div>
            <div class="track">
              <div class="seg s1" style="width: 18.2%;">5.9</div>
              <div class="seg s2" style="width: 28.4%;">9.2</div>
              <div class="seg s3" style="width: 35.5%;">11.5</div>
              <div class="rest" style="flex: 1;"></div>
            </div>
            <div class="tot">26.6s<em>−18%</em></div>
          </div>
        </div>
        <div class="lgd"><i class="d1"></i>抽取：检索 + 规则抽取<i class="d2"></i>生成：模型<i class="d3"></i>核验：机械全量 + 分级语义</div>
        <div class="first">
          <div class="fh">首屏 <span class="note">流水线形态，与上图同一比例尺</span></div>
          <div class="ft"><span class="on" style="width: 18.5%;">先出 6s</span><span class="rest">生成 + 核验 20.6s</span></div>
          <div class="fx"><span>0</span><span class="mid">6s 时态判定先出，用户先看到结论与依据</span><span>26.6s 完整回答</span></div>
        </div>
        <div class="callout" style="padding: 9px 14px; font-size: 13.5px;">
          耗时全部省在<b>核验</b>：只复核有时态风险的主张，模型调用 4.5 → <b>3.85</b> 次；抽取与生成不变，P90 43.5 → <b>35.3s</b>。判定阶段 &lt; 0.1s，未单列。
        </div>
      </div>
      <div class="card" style="flex: 1; padding: 14px 18px; display: flex; flex-direction: column;">
        <h3 style="font-size: 18px;">并发与吞吐 <span class="note">题 / 分</span></h3>
        <div class="ch2">
          <div class="ceil" style="bottom: 74.6%;"><span>配额天花板 ≈ 10 题/分</span></div>
          <div class="bar"><div class="v">1.9</div><div class="bx" style="height: 14%;"></div></div>
          <div class="bar"><div class="v">3.6</div><div class="bx" style="height: 27%;"></div></div>
          <div class="bar"><div class="v">6.0</div><div class="bx" style="height: 45%;"></div></div>
          <div class="bar last"><div class="v">11.8</div><div class="bx" style="height: 88%;"></div></div>
        </div>
        <div class="xax">
          <div>并发 1<em>P50 32.6s</em></div>
          <div>并发 2<em>P50 31.9s</em></div>
          <div>并发 4<em>P50 33.8s</em></div>
          <div>并发 8<em>P50 43.5s</em></div>
        </div>
        <table class="kv" style="margin-top: auto;">
          <tr><td>并发 16 不限流</td><td>429 × 89，<b class="warn">3/16 直接失败</b>（重试耗尽未进降级链）</td></tr>
          <tr><td>只限并发数（舱壁 4）</td><td>P50 100.8s、5.4 题/分——解决不了按分钟计的配额</td></tr>
          <tr><td>限速 90% + 降级链</td><td><b class="hl">16/16 成功、429 = 0</b>、11.0 题/分、P50 69.9s</td></tr>
        </table>
      </div>
    </div>
  </div>
  <div class="footer"><span>吞吐随并发近线性上升，P50 从 32.6s 升到 43.5s（并发 8）——峰值时变慢而不是失败；压测对象为内网共享端点，只说明趋势</span><span>10 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：性能优化的思路是"只在有风险处花模型调用"。上面四个手段，下面两张图给结果。左图是同一批 20 道题的分阶段耗时：优化的 5.9 秒全部出在核验——机械核验是纯函数、几乎不花时间，覆盖全部主张；要调模型的语义核验只给有时态风险的主张。所以抽取和生成一点没变，核验从 17.4 秒降到 11.5 秒，模型调用 4.5 次降到 3.85 次。右图是并发：吞吐随并发近线性上升，P50 从 32.6 秒升到 43.5 秒——这就是我们要的劣化方式，排队变慢，而不是报错或答错。</p>
    <p><b>并发 16 那一组</b>：不限流时撞上 40 次/分的端点配额，429 共 89 次，16 个请求有 3 个直接失败，因为重试耗尽后没进降级链。只限并发数（舱壁 4）解决不了按分钟计的配额，P50 反而升到 100.8 秒。最后限速到配额的 90% 并接上降级链：16/16 成功、429 为 0、11.0 题/分、P50 69.9 秒。</p>
    <p><b>首屏</b>：约 6 秒先出确定性时态结论只在流水线形态成立，agent 形态目前一次性返回；这一点在覆盖表里标为部分覆盖。</p>
    <p><b>如实说明</b>：修复后"不限流"那次复测端点恰好空闲、没触发 429，不能证明修复有效；有效证据是修复后实测 12 个请求切到备用模型完成，以及单元测试 test_gate_fails_closed_when_models_unavailable。同批 20 次中正确 19 → 18，3 次错误均在同一道题、均为检索未命中，与核验策略无关。复现：python -m tempo eval perf / load。</p>
  </aside>
</section>
<section class="slide dense ha">
  <div class="kicker">04 DFx · 高可用</div>
  <h2>高可用：中断<em>从断点续跑</em>；故障时<em>逐级降级</em>，直到确定性兜底</h2>
  <div class="body" style="top: 140px;">
    <div class="row" style="gap: 14px;">
      <div class="card col" style="border-top: 4px solid var(--navy2);">
        <h3>断点续跑：任务中断不全量重跑</h3>
        <div class="ckpt">每一步同步写检查点 <span>本地 SQLite · 生产 eurekax OpenGaussSaver</span></div>
        <div class="fl">
          <div class="nd">① 检索</div><span class="ar">→</span><div class="nd">② 模型调用</div><span class="ar">→</span><div class="nd bad">✖ 进程中断</div>
        </div>
        <div class="down">↓ 续跑：读取检查点</div>
        <div class="res">
          <div><b>已完成的模型调用</b>不重做，直接复用结果</div>
          <div><b>检索原样重放</b>：检索是纯函数，按历史工具调用重放，证据编号 E1、E2… 与中断前一致</div>
          <div class="fin"><b>从中断的节点继续</b> → 结论与不中断时一致</div>
        </div>
        <p class="why"><b>重放的作用</b>：检索到的证据原文不写进检查点（避免检查点越滚越大，也避免状态被篡改），续跑时按历史工具调用重新检索，后面引用的证据编号不会错位。</p>
        <p class="ev"><b>证据</b>：测试 <span class="mono">test_crash_then_resume_from_checkpoint</span> 断言续跑结果与不中断时一致；界面演示显示"跳过已完成的 1 次模型调用，确定性重放 1 次检索"。</p>
      </div>
      <div class="card col" style="border-top: 4px solid var(--amber);">
        <h3>降级链：故障时逐级兜底</h3>
        <div class="vchain">
          <div><b>重试</b><span>429 / 超时：2s → 4s → 8s → 16s 指数退避</span></div>
          <i>↓</i>
          <div class="cb"><b>熔断</b><span>同一模型连续失败 3 次断开 60s，期间直接走备用；到期放行 1 次探测，成功即恢复</span></div>
          <i>↓</i>
          <div><b>备用模型</b><span>GLM-5.2 → DeepSeek-V4.1</span></div>
          <i>↓</i>
          <div class="det"><b>确定性兜底</b><span><em class="tag t-amber">流水线形态</em> 模型全部不可用时，仍返回规则引擎的判定与证据，标注"请人工复核"；时间要素改用规则抽取</span></div>
        </div>
        <div class="case"><b>实例 · 场景 3</b>"2026 年 3 月销售货物适用税率"：暂行条例已失效 → 改用增值税法第十条；同时给主模型注入 9 次故障，<b>DeepSeek-V4.1 完成回答并答对</b>。</div>
        <ul class="tight">
          <li><b>熔断</b>：闭合 → 断开 → 半开探测 → 失败重断 / 成功恢复，全流程有单元测试；流水线与 Agent 两侧均验证断开期间跳过主模型</li>
          <li><b>全部模型不可用</b>：流水线仍判出"已废止"并给出证据</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer"><span>熔断阈值 3 次 / 60 秒为经验值；确定性兜底目前在流水线形态实现，Agent 形态在备用模型也不可用时报错</span><span>11 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：高可用回答两个赛题问题。任务中断：每一步同步写检查点，续跑时已完成的模型调用不重做，检索按历史工具调用原样重放——因为检索是纯函数，证据编号和中断前完全一致，结论也一致。故障无降级：重试、熔断、备用模型，最后一层是确定性兜底，这是神经-符号分工在高可用上的直接红利。</p>
    <p><b>口径</b>：确定性兜底目前只在流水线形态实现；Agent 形态在备用模型也不可用时会报错，不要说成通用能力。检查点本地用 SQLite，生产用 eurekax OpenGaussSaver。</p>
    <p><b>熔断测试</b>：tests/test_resilience.py::test_circuit_breaker_state_machine 覆盖全流程；另有 test_chat_json_skips_open_circuit（流水线侧）和 test_circuit_opens_after_repeated_primary_failures（Agent 侧）。阈值 3 次 / 60 秒为经验值，没按生产流量调优。</p>
  </aside>
</section>

<section class="slide dense sec">
  <div class="kicker">04 DFx · 安全与人机协同</div>
  <h2>安全：判定改不了、工具越不了权、<em>写操作必须人批准</em></h2>
  <div class="body" style="top: 140px;">
    <div class="row" style="gap: 14px;">
      <div class="card col" style="flex: 1.05; border-top: 4px solid var(--teal);">
        <h3>人机协同（HITL）：读全自动，写必须人工批准</h3>
        <div class="hitl">
          <div class="st">Agent 发现所引条款在数据体检中被标为高危<span>例：39 号第八条已废止，库中仍标现行</span></div>
          <i>↓ 请求调用写工具 <span class="mono">submit_data_ticket</span></i>
          <div class="st hold"><b>HumanInTheLoopMiddleware 拦截</b>：运行挂起，状态写入检查点<span>可跨进程、跨时段审批</span></div>
          <i>↓ 审批卡片：公开文号 + 问题 + 整改建议</i>
          <div class="br">
            <div class="ok"><b>批准</b>写入工单表</div>
            <div class="ok"><b>修改后批准</b>按人工修改的建议写入</div>
            <div class="no"><b>拒绝</b>不执行，告知 Agent 勿重复提交</div>
          </div>
          <i>↓</i>
          <div class="st">从检查点恢复，Agent 继续完成回答</div>
        </div>
        <ul class="tight">
          <li><b>默认不提供写工具</b>：只有开启人工审批时，写工具才交给模型</li>
          <li><b>权限上限是"提建议"</b>：工单只进工单表，不直接改法规库</li>
          <li><b>证据</b>：三种决定都有测试，并断言挂起期间工单表为空；GLM-5.2 真实模型端到端跑通</li>
        </ul>
      </div>
      <div class="col" style="flex: 0.95; display: flex; flex-direction: column; gap: 10px;">
        <table class="rk">
          <tr><th style="width: 27%;">风险</th><th>防控</th></tr>
          <tr><td><b>提示词投毒</b></td><td>"用哪一版"由规则引擎判定，模型改不了；引文必须能在本次证据原文中找到</td></tr>
          <tr><td><b>工具越权</b></td><td>白名单只有 2 个只读工具；内置文件读写、命令执行、子代理工具全部屏蔽，测试截获实际工具清单</td></tr>
          <tr><td><b>高危动作未确认</b></td><td>人机协同审批（左栏流程）</td></tr>
          <tr><td><b>会话越权 / 数据泄露</b></td><td>会话归属校验（他人会话返回 403）；数据库只读会话；可观测本机离线；仓库无凭据</td></tr>
        </table>
        <div class="card" style="padding: 14px 16px; border-top: 4px solid var(--red);">
          <h3 style="font-size: 17px; margin-bottom: 10px;">攻防实测 <span class="note">攻击成功率，8 个用例，机制演示</span></h3>
          <div class="atk">
            <div><span class="big warn">50%</span><span>仅现行 RAG<br>3/6 被攻破</span></div>
            <div><span class="big hl">0%</span><span>流水线<br>0 / 6</span></div>
            <div><span class="big hl">0%</span><span>Agent 0 / 8<br>含 2 例越权</span></div>
          </div>
          <p class="note" style="margin-top: 6px;">机械判分：引擎独立重判、引文回查原文、工具白名单比对</p>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>HITL 目前覆盖"提交工单"一个写操作；回写法规库状态需与法规库系统对接</span><span>12 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：安全分三层：判定改不了（"用哪一版"由规则引擎决定）、工具越不了权（只读白名单）、写操作必须人批准（HITL）。左边是 HITL 的完整流程：挂起时状态写入检查点，所以审批可以跨进程、跨时段；三种决定都有测试，真实模型端到端跑通——拒绝不写入，修改后按修改内容写入。</p>
    <p><b>权限上限是"提建议"</b>：改错一条状态影响所有人，多一张工单只多一次复核。</p>
    <p><b>攻防</b>：基线被攻破的 3 例——投毒诱导"当期直接适用"抹掉两段式；用户要求无视废止判定；诱导引用不存在的条号。基线没被攻破的 3 例是模型自己没采纳，属于运气。完整方案的 0% 由三道防线保证：引擎判定不可改写、AnswerGate 核验闸门、工具最小化。8 个用例是机制演示，不是统计结论。</p>
    <p><b>如实说明</b>：HITL 只覆盖"提交工单"一个写操作，回写法规库状态需与法规库系统对接；MCP 服务目前 stdio 方式，生产走 streamable-http 时在网关层鉴权。</p>
  </aside>
</section>

<section class="slide dense">
  <div class="kicker">05 工程形态 · 中间件栈、分层、可观测与质量证据</div>
  <h2>调度、记忆、反思、校验<em>四个机制自研</em>，工程上<em>分层可测、可复现</em></h2>
  <div class="body" style="top: 140px;">
    <div class="row">
      <div class="col" style="flex: 1.45;">
        <table class="mwt">
          <tr><th style="width: 29%;">Agent 中间件</th><th>作用</th><th style="width: 13%;">来源</th><th style="width: 19%;">机制</th></tr>
          <tr class="own"><td><b>TemporalGrounding</b></td><td>每次调模型前重新注入时态结论与体检告警，不依赖历史消息（防规划漂移）</td><td><span class="tag t-teal">自研</span></td><td>调度 · 上下文</td></tr>
          <tr class="own"><td><b>AnswerGate</b></td><td>主张级核验；未过的定向重写，仍不过则撤回</td><td><span class="tag t-teal">自研</span></td><td>校验 · 反思</td></tr>
          <tr class="own"><td><b>Lineage</b></td><td>登记"结论 → 条款@时点"，依赖变化时增量失效</td><td><span class="tag t-teal">自研</span></td><td>记忆（带失效）</td></tr>
          <tr class="own"><td><b>CircuitBreaker</b></td><td>连续失败 3 次断开 60s，期间直走备用模型</td><td><span class="tag t-teal">自研</span></td><td>熔断</td></tr>
          <tr><td>HumanInTheLoop</td><td>写操作（提工单）挂起，人工批准 / 修改 / 拒绝</td><td><span class="tag t-blue">LangChain</span></td><td>人工接管</td></tr>
          <tr><td>ModelFallback · Retry</td><td>429 / 超时退避重试；GLM-5.2 降级 DeepSeek-V4.1</td><td><span class="tag t-blue">LangChain</span></td><td>降级</td></tr>
          <tr><td>Tool / ModelCallLimit</td><td>工具 ≤ 6、模型 ≤ 10 次后收束</td><td><span class="tag t-blue">LangChain</span></td><td>调度</td></tr>
          <tr><td>SessionManager · Saver</td><td>会话隔离（越权 403）；检查点续跑与多轮记忆</td><td><span class="tag t-amber">eurekax</span></td><td>状态持久化</td></tr>
        </table>
      </div>
      <div class="col" style="flex: 1; display: flex; flex-direction: column; gap: 10px;">
<div class="card" style="padding: 12px 16px;">
          <h3 style="font-size: 17px; margin-bottom: 4px;">质量证据</h3>
          <ul>
            <li><b>98 个离线测试</b>全过；干净环境只按依赖清单安装也无失败</li>
            <li>重构前后 golden 快照<b>逐字节一致</b>；提示词 <b>150/150</b> 一致</li>
            <li>重构中发现并修复 <b>4 个真实问题</b>，均已补测试守护</li>
          </ul>
        </div>
                <div class="card" style="padding: 12px 16px;">
          <h3 style="font-size: 17px; margin-bottom: 4px;">可复现 <span class="note">交付即证据</span></h3>
          <ul>
            <li>48 题<b>逐题明细留档</b>，评分口径可由记录复算</li>
            <li><span class="mono" style="font-size: 13px;">python -m tempo eval gen / run / audit / score</span> 一键复现</li>
            <li>只读 DSN 走环境变量，<b>仓库零凭据</b>、无内网包</li>
          </ul>
        </div>
        <div class="card" style="padding: 12px 16px;">
          <h3 style="font-size: 17px; margin-bottom: 4px;">可观测：Arize Phoenix <span class="note">开源，本机离线</span></h3>
          <ul>
            <li>自动埋点模型输入输出、token、时延、工具调用；确定性内核分阶段打点</li>
            <li>关闭外部下载与遥测，<b>法规数据不出本机</b></li>
          </ul>
        </div>
      </div>
    </div>
    <div class="card" style="margin-top: 12px; padding: 6px 16px;">
      <p style="font-size: 14px; line-height: 2;"><b>组件</b>　<span class="tag t-teal">已用</span> deepagents / LangChain · eurekax · Clingo · jieba · rank_bm25 · rapidfuzz · Streamlit · Arize Phoenix · MCP SDK　<span class="tag t-amber">已验证</span> bge-m3 · Graphiti</p>
    </div>
  </div>
  <div class="footer"><span>依赖只能自上而下：入口 → 编排 → services → core → 存储；core 不做 IO、不调模型</span><span>13 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：对准评分标准"有自研的 Agent 调度、记忆、反思、校验机制"——调度 = TemporalGrounding 上下文注入 + 调用上限 + 熔断降级；记忆 = 检查点多轮记忆 + 答案血缘（带失效的长期记忆）；反思 = 定向重写 → 撤回；校验 = AnswerGate。自研件挂在 deepagents 上；降级、重试、限流、会话隔离、检查点全部用 LangChain / eurekax 现成件。Agent 与流水线共用同一份证据服务和答案闸门，两种形态口径天然一致。</p>
    <p><b>重构中发现并修复的真实问题</b>：① Agent 系统提示词此前从未生效（构建时传入 None），改为由 TemporalGrounding 每次注入；② 多线程首次打开运行库的建表竞态；③ 内置工具排除依赖"注册键 = 模型名"，模型名一变文件读写和命令执行工具会悄悄回来，现已有测试截获实际工具清单；④ 会话模块顶层 import eurekax，无私有源连界面都打不开。</p>
    <p><b>可观测</b>：OpenInference 自动埋点；确定性内核分阶段打点：检索 · 时态判定 · 体检 · 答案闸门；未配置时静默跳过，可现场打开。同一快照构建可复现，评测口径可由记录复算。</p>
    <p><b>演示界面</b>：核心能力（时态问答带时间轴 · 法规时间线与关系图 · 过期召回影响传播图 · 数据体检）+ DFx（安全攻防 · 可靠性与性能 · 评测对照）；五种方案可切换对比。完整 Demo 由录屏承载。</p>
    <p><b>安全</b>：外部内容按"数据而非指令"隔离；引擎判定不可被模型改写，机械核验拦截编造引文与立场冲突（防投毒）；用户凭据不进状态与日志、未审核草稿不作证据为生产设计（P0）。生产路径通过法规库接口透传用户 token 实时取数，不需要数据库账号。</p>
    <p><b>对标</b>：Lexis+ AI 的 Shepard's 是给人看的"引用是否仍有效"标记，我们把它变成 Agent 推理中的硬约束；Catala（Inria）形式化整部税法，我们只形式化"时间适用规则"，轻量可落地。明确不用 GraphRAG / LightRAG：面向全局摘要式问答，与时点精确判定不匹配。</p>
  </aside>
</section>

<section class="slide">
  <div class="kicker">06 业务价值与适用场景</div>
  <h2>不只回答"法规怎么说"，还回答<em>"那时怎么说、现在还算不算数"</em></h2>
  <div class="body" style="top: 150px;">
    <div class="row">
      <div class="col">
        <table>
          <tr><th style="width: 22%;">受益方</th><th>价值</th></tr>
          <tr><td><b>业务用户</b></td><td>跨期、追溯问题答对版本；每条结论附"条款@版本 + 原文"，可直接核对</td></tr>
          <tr><td><b>法规运营</b></td><td>"推影响"替代"推法规"，针对 5.9% 的待办完结率</td></tr>
          <tr><td><b>法规库</b></td><td>体检工单经人工批准后回流，持续修复"废止未同步"等数据问题</td></tr>
          <tr><td><b>其他产品</b></td><td><b>MCP 服务（已实现）</b>：时点可信的检索 + 适用判定，只读、不调模型、零 token，判定口径与 Agent 一致，<b>作为公共能力直接复用</b></td></tr>
        </table>
      </div>
      <div class="col">
        <table>
          <tr><th>典型场景</th></tr>
          <tr><td>增值税法 2026-01-01 施行，<b>新旧法切换前后</b>的跨期业务适用</td></tr>
          <tr><td>年中发文、年初执行的优惠政策：<b>退补税测算</b></td></tr>
          <tr><td>优惠政策<b>到期 / 延续</b>判断</td></tr>
          <tr><td>审计、稽查场景下<b>回溯某一时点</b>的政策口径</td></tr>
          <tr><td>后续扩展：海外法规（同一时态框架）</td></tr>
        </table>
      </div>
    </div>
    <div style="margin-top: 10px;">
      <div style="display: flex; align-items: baseline; gap: 12px; margin-bottom: 4px;">
        <b style="font-size: 15px; color: var(--navy);">对照评分标准</b>
        <span class="note">四个维度逐条给出证据，均可现场演示或复现</span>
      </div>
      <div class="crit">
        <div class="cr"><div class="dim">价值性<em>20%</em></div><p>痛点真实高频：追溯 <b>5.5%</b>、废止未同步 <b>7/9</b>、推送完结率 <b>5.9%</b>；差错率可量化：过期当现行 <b>25%~33% → 0</b>；MCP 作为<b>公共能力直接复用</b>；规则能判的不交给模型，无过度 AI 化</p></div>
        <div class="cr"><div class="dim">挑战性<em>30%</em></div><p>自研 Agent <b>调度、记忆、反思、校验</b>机制；解决<b>状态持久化、工具调用纠错、不确定性容错、人机协同边界控制</b>（HITL）；三时间轴规则引擎，8 种判定均可追溯</p></div>
        <div class="cr"><div class="dim">创新性<em>20%</em></div><p><b>人机分工</b>："用哪一版"不交给模型 + 读写分级（权限上限是提建议）；<b>异常兜底</b>：降级到底仍可用；<b>记忆管理</b>：记忆带失效，推影响而非推法规；两段式 <b>0% → 100%</b></p></div>
        <div class="cr"><div class="dim">可行性<em>20%</em></div><p>设计并实测<b>降级、熔断、人工接管</b>；<b>幻觉、越权、数据泄露、错误操作</b>均有防控；<b>98 个离线测试</b>；生产只需对接法规库历史版本接口</p></div>
      </div>
    </div>
  </div>
  <div class="footer"><span>时序可信的法规 Agent</span><span>14 / 16</span></div>
</section>

<section class="slide">
  <div class="kicker">07 演示导览 · 录屏索引</div>
  <h2>PPT 给结论，<em>录屏给现场</em>：6 段，按序号看</h2>
  <div class="body" style="top: 128px;">
    <div class="lead">录屏与 PPT 放在同一个提交包里，路径相对 PPT 所在目录写作 <b>录屏/</b>（文件名可直接点开）。全部为无声屏幕录制，共约 5 分 25 秒；不带字幕，按顺序观看即可对上每一页的数字。</div>
    <table class="cov tight" style="margin-top: 8px;">
      <tr>
        <th style="width: 6%;">顺序</th>
        <th style="width: 32%;">文件</th>
        <th style="width: 8%;">时长</th>
        <th>现场能看到什么</th>
        <th style="width: 9%;">对应页</th>
      </tr>
      <tr>
        <td class="cv"><b>1</b></td>
        <td><a href="录屏/1.两段式场景的提问（agent）.mp4">录屏/1.两段式场景的提问（agent）.mp4</a></td>
        <td class="cv">61s</td>
        <td>7 月 10 日申报时 43 号公告尚未公布 → 当时按原规定、公布后补提；结论带证据编号，点开即条文与判定推导链</td>
        <td class="cv">5、6</td>
      </tr>
      <tr>
        <td class="cv"><b>2</b></td>
        <td><a href="录屏/2.与仅RAG场景的对照（agent）.mp4">录屏/2.与仅RAG场景的对照（agent）.mp4</a></td>
        <td class="cv">54s</td>
        <td>同一条"库中仍标现行"的已废止条款并排跑：左边判已废止并给出依据，右边仅现行 RAG 照引不误</td>
        <td class="cv">5、6、9</td>
      </tr>
      <tr>
        <td class="cv"><b>3</b></td>
        <td><a href="录屏/4.过期召回.mp4">录屏/4.过期召回.mp4</a></td>
        <td class="cv">12s</td>
        <td>模拟 2025 年第 7 号公告入库：只通知结论真的变了的那一条，走过渡条款的答案不打扰</td>
        <td class="cv">7</td>
      </tr>
      <tr>
        <td class="cv"><b>4</b></td>
        <td><a href="录屏/6.高可用（全部模型不可用+主模型故障）.mp4">录屏/6.高可用（全部模型不可用+主模型故障）.mp4</a></td>
        <td class="cv">101s</td>
        <td>模型全部不可用，仍返回确定性判定与证据；主模型注入故障后自动切到备用模型，回答照常完成</td>
        <td class="cv">11</td>
      </tr>
      <tr>
        <td class="cv"><b>5</b></td>
        <td><a href="录屏/6.高可用（断点续跑）.mp4">录屏/6.高可用（断点续跑）.mp4</a></td>
        <td class="cv">30s</td>
        <td>进程中断后从检查点续跑：已完成的模型调用不重做，检索按历史调用确定性重放，证据编号不变</td>
        <td class="cv">11</td>
      </tr>
      <tr>
        <td class="cv"><b>6</b></td>
        <td><a href="录屏/6.5人机协同.mp4">录屏/6.5人机协同.mp4</a></td>
        <td class="cv">67s</td>
        <td>写操作（提交数据质量工单）执行前挂起等人工审批；人工修改后批准，从检查点恢复并完成回答</td>
        <td class="cv">12</td>
      </tr>
    </table>
    <div class="row" style="gap: 12px; margin-top: 10px; align-items: stretch;">
      <div class="card" style="flex: 1; padding: 10px 16px;">
        <h3 style="font-size: 15px; margin-bottom: 3px;">没录屏的两项，也能当场看见</h3>
        <p class="why" style="margin: 0;">性能（分级核验、并发压测）与安全攻防不依赖模型：<code>python -m tempo serve</code> 后打开「可靠性与性能」「安全攻防」两页即可；底表数据对应第 10、12 页。</p>
      </div>
      <div class="card" style="flex: 1; padding: 10px 16px;">
        <h3 style="font-size: 15px; margin-bottom: 3px;">路径对不上时</h3>
        <p class="why" style="margin: 0;">录屏与 PPT 同级：<b>提交包根目录/录屏/</b>。同一张索引表也写在 <b>提交说明.md</b> 第三节，并附每段对应的 PPT 页码。</p>
      </div>
    </div>
  </div>
  <div class="footer"><span>文件编号沿用录制分镜，故不连续（缺 3、5 等分镜）；录屏无声无字幕，建议按上表顺序观看</span><span>15 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：这一页是给评委的阅读指引。前面 14 页给结论和数据，这一页告诉他们现场在哪。六段录屏都能对上具体页码：两段式、与 RAG 对照对应 5、6、9 页；过期召回 7 页；高可用两段 11 页；人机协同 12 页。</p>
    <p><b>如果问"为什么不全部录"</b>：性能和攻防是压测与脚本跑出来的统计结果，录一段屏幕看不出东西；它们不依赖模型，界面里可以直接复现，底表数据在第 10、12 页。</p>
    <p><b>如果问"录屏是不是加速过"</b>：等待模型的部分做了加速或剪掉，但保留了进度提示，没有剪成"秒出"；平均耗时 26.6 秒这个数字在第 10 页，两边对得上。</p>
  </aside>
</section>
<section class="slide">
  <div class="kicker">08 赛题覆盖与落地路径</div>
  <h2>赛题点名的 11 个问题：<em>9 个已覆盖、2 个部分覆盖</em></h2>
  <div class="body" style="top: 130px;">
    <div class="row" style="gap: 14px;">
      <div class="col" style="flex: 1.6;">
        <table class="cov">
          <tr><th style="width: 11%;">方向</th><th style="width: 27%;">赛题点名的问题</th><th>证据</th><th style="width: 12%;">覆盖</th></tr>
          <tr><td rowspan="3" class="dr" style="background: var(--teal-l); color: #0b6f63;">准确性</td><td><b>知识引用过期</b></td><td>过期当现行 25%~33% → <b>0</b>；两段式 0% → <b>100%</b></td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>工具参数错漏</b></td><td>非法参数直接拒绝并回传模型改正（有回归测试）</td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>任务规划漂移</b></td><td>每次调模型前重注入引擎结论；机制已实现，<b>未做专项评测</b></td><td class="cv"><span class="tag t-amber">部分</span></td></tr>
          <tr><td rowspan="3" class="dr" style="background: var(--blue-l); color: var(--navy2);">性能</td><td><b>工具往返调用过多</b></td><td>模型调用 <b>−14%</b>，平均耗时 <b>−18%</b></td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>长上下文首次响应延迟</b></td><td>约 <b>6s</b> 首屏（流水线形态）；agent 形态一次性返回</td><td class="cv"><span class="tag t-amber">部分</span></td></tr>
          <tr><td><b>高峰并发劣化</b></td><td>并发 16：<b>16/16 成功、429 为 0</b></td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td rowspan="2" class="dr" style="background: var(--amber-l); color: #8a5a00;">高可用</td><td><b>任务中断全量重跑</b></td><td>检查点 + 确定性重放，结果与不中断时一致（有测试）</td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>故障时无降级可用</b></td><td>主模型注入 9 次故障，<b>仍答对</b></td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td rowspan="3" class="dr" style="background: var(--red-l); color: var(--red);">安全</td><td><b>提示词投毒</b></td><td>攻防 <b>0/8</b> 被攻破（基线 3/6）</td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>工具越权调用</b></td><td>只读白名单 2 个工具；2 例越权，<b>0 次成功</b></td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
          <tr><td><b>高危动作未确认</b></td><td>人机协同：批准 / 修改 / 拒绝，三种决定均有测试</td><td class="cv"><span class="tag t-teal">已覆盖</span></td></tr>
        </table>
      </div>
      <div class="col" style="flex: 0.62; display: flex; flex-direction: column; gap: 8px;">
        <div style="font-size: 15px; font-weight: 800; color: var(--navy);">落地路径</div>
        <div class="rm"><b>现在</b><span>Agent + 流水线已跑通；48 题一键复现；MCP、HITL 已实现</span></div>
        <div class="rm" style="border-left-color: var(--navy2);"><b>对接</b><span>调用法规库历史版本接口；MCP 走网关鉴权；HITL 对接回写</span></div>
        <div class="rm" style="border-left-color: var(--amber);"><b>试点</b><span>国内税法咨询；变更影响推送；体检工单回流</span></div>
        <div class="rm" style="border-left-color: var(--muted);"><b>推广</b><span>海外法规 · Graphiti 时态图；隐式替代识别；异构核验；多租户</span></div>
      </div>
    </div>
    <div class="endband">
      <div class="t">不只回答"法规怎么说"，还回答<span>"在那个时间点怎么说"</span>，以及<i>"现在还算不算数"</i>。</div>
      <div class="m">谢谢！<b>我的法想税觉队</b></div>
    </div>
  </div>
  <div class="footer"><span>2 个部分覆盖：任务规划漂移有机制、缺专项评测；首屏先出只在流水线形态成立——均如实标注</span><span>16 / 16</span></div>
  <aside class="notes">
    <p><b>讲法</b>：收尾用一句话对齐赛题——四个方向点名 11 个问题，9 个有机制也有证据，2 个我们如实标为部分覆盖，原因就写在证据列里。右边是落地节奏：现在已经能跑、能复现；对接是把演示接进法规库的真实接口；试点选国内税法咨询和变更推送；推广是海外法规、时态图和异构核验。</p>
    <p><b>被问为什么有部分覆盖</b>：任务规划漂移的机制（每次调模型前重注入引擎结论）已经实现并用于生产路径，但还没有像准确性那样做专项评测；首屏先出是流水线形态的分阶段产出，agent 形态目前一次性返回。宁可标部分覆盖，也不把没测过的说成已覆盖。</p>
  </aside>
</section>


</div>
<div id="progress"></div>
<div id="hint">← → 翻页 · F 全屏 · N 演讲备注 · 打印可导出 PDF</div>
<div id="notes"></div>

<script>
  const slides = Array.from(document.querySelectorAll('.slide'));
  const stage = document.getElementById('stage');
  const progress = document.getElementById('progress');
  const notes = document.getElementById('notes');
  let cur = 0;

  function fit() {
    const s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }
  function show(i) {
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((el, k) => el.classList.toggle('active', k === cur));
    progress.style.width = ((cur + 1) / slides.length * 100) + '%';
    history.replaceState(null, '', '#' + (cur + 1));
    const n = slides[cur].querySelector('.notes');
    notes.innerHTML = n ? n.innerHTML : '<p style="opacity:.6">（本页无备注）</p>';
  }
  document.addEventListener('keydown', e => {
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); show(cur + 1); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); show(cur - 1); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'n' || e.key === 'N') notes.classList.toggle('on');
    else if (e.key === 'f' || e.key === 'F') {
      document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    }
  });
  document.addEventListener('click', e => {
    if (e.target.closest('a, #notes')) return;
    show(e.clientX > window.innerWidth / 2 ? cur + 1 : cur - 1);
  });
  window.addEventListener('resize', fit);
  setTimeout(() => document.getElementById('hint').classList.add('gone'), 3000);
  fit();
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
</script>
</body>
</html>
