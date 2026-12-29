const notifyButton=document.getElementById('notify');
notifyButton?.addEventListener('click',async()=>{
 const status=document.getElementById('notify-status');
 if(!('Notification' in window)){status.textContent='This browser does not support notifications.';return;}
 if(Notification.permission==='denied'){
  status.textContent='Notifications are currently blocked. In Chrome, click the site-controls icon beside the address bar → Site settings → Notifications → Allow. Then reload PlantCare and click Enable notifications again.';
  return;
 }
 const permission=await Notification.requestPermission();
 if(permission==='granted'){
  status.textContent='Notifications are enabled. PlantCare will show due-task alerts when you open the reminders page.';
  showDueNotifications();
 }else{
  status.textContent='Permission was not granted. If you selected Block, change Notifications to Allow in the browser site settings, reload and try again.';
 }
});
function showDueNotifications(){
 if(!('Notification' in window)||Notification.permission!=='granted')return;
 const data=document.getElementById('due-reminders');
 if(!data)return;
 let tasks=[];try{tasks=JSON.parse(data.textContent||'[]')}catch{return;}
 if(!tasks.length)return;
 const today=new Date().toISOString().slice(0,10);
 const key='plantcare-notified-'+today;
 if(sessionStorage.getItem(key))return;
 sessionStorage.setItem(key,'1');
 new Notification('PlantCare: care tasks due',{body:tasks.slice(0,3).map(x=>`${x.plant}: ${x.task}`).join(' · ')});
}
showDueNotifications();
const status=document.getElementById('notify-status');
if(status&&'Notification'in window){
 if(Notification.permission==='granted')status.textContent='Notifications are enabled in this browser.';
 else if(Notification.permission==='denied')status.textContent='Notifications are blocked. Use the site-controls icon beside the address bar → Site settings → Notifications → Allow, then reload.';
}
