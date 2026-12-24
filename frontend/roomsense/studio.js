const endpoint='/api/roomsense/layouts'
let snapshots=[]
async function update(action){
 try{
  if(action)await action()
  const res=await fetch(endpoint)
  if(!res.ok)throw Error()
  snapshots=await res.json()
  $('saved').replaceChildren(...snapshots.map(s=>new Option(s.name+' · #'+s.id,s.id)))
  $('load').disabled=$('remove').disabled=!snapshots.length
 }catch{$('message').textContent='Cannot access layouts. Check the local FastAPI server.'}
}
$('save').onclick=()=>update(async()=>{
 const name=$('title').value.trim()
 if(!name){$('message').textContent='Name your layout first.';return}
 const data={name,x_cm:+$('x').value,y_cm:+$('y').value,rug:$('rug').checked,curtains:$('cur').checked,baseline_s:+$('baseline').value}
 const res=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
 if(!res.ok)throw Error()
 $('message').textContent='Saved '+name+' on this server.'
})
$('load').onclick=()=>{
 const v=snapshots.find(l=>l.id===+$('saved').value)
 if(!v)return
 stopSound()
 $('title').value=v.name;$('x').value=v.x_cm;$('y').value=v.y_cm
 $('cur').checked=v.curtains;$('rug').checked=v.rug;$('baseline').value=v.baseline_s
 render();$('message').textContent='Loaded '+v.name
}
$('remove').onclick=()=>update(async()=>{
 const id=$('saved').value
 if(!id||!confirm('Delete this saved layout?'))return
 if(!(await fetch(endpoint+'/'+id,{method:'DELETE'})).ok)throw Error()
 $('message').textContent='Deleted saved layout.'
})
update()
