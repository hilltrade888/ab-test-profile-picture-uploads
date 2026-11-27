const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:1.5});
for(const f of ['variation1-photo-spotlight','variation2-save-nudge']){await p.goto('file://'+__dirname+'/'+f+'.html');await p.screenshot({path:__dirname+'/../docs/mockups/'+f+'.png'});}await b.close();})();
