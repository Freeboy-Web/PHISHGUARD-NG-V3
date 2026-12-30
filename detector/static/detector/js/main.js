document.addEventListener("DOMContentLoaded", function(){


/* =====================================================
   PHISHGUARD NG V3
   CYBER GLOBE + DASHBOARD ANIMATIONS
===================================================== */


/* ===============================
   CYBER GLOBE V3 AI NETWORK
================================ */

const canvas = document.getElementById("networkGlobe");


if(canvas){

const ctx = canvas.getContext("2d");


const size = 450;

canvas.width = size;
canvas.height = size;


const center = {
    x:size/2,
    y:size/2
};


const radius = 160;


let nodes=[];

let packets=[];

let scanAngle=0;



// Create globe nodes

for(let i=0;i<100;i++){

let theta=Math.random()*Math.PI*2;

let phi=Math.acos(
(Math.random()*2)-1
);


nodes.push({

theta,
phi,

speed:
Math.random()*0.004+0.002

});


}



// Create moving packets

for(let i=0;i<20;i++){

packets.push({

node:
Math.floor(
Math.random()*nodes.length
),

progress:
Math.random(),

speed:
Math.random()*0.01+0.005

});


}





function drawGlobe(){


ctx.clearRect(
0,
0,
size,
size
);



/* Globe Outer Ring */


ctx.beginPath();

ctx.arc(
center.x,
center.y,
radius,
0,
Math.PI*2
);


ctx.strokeStyle=
"rgba(0,184,255,.55)";


ctx.lineWidth=2;

ctx.stroke();





/* Radar Scan */


scanAngle+=0.02;


ctx.beginPath();

ctx.moveTo(
center.x,
center.y
);


ctx.arc(
center.x,
center.y,
radius,
scanAngle,
scanAngle+0.5
);


ctx.closePath();


ctx.fillStyle=
"rgba(0,184,255,.08)";


ctx.fill();






let projected=[];



nodes.forEach((node,index)=>{


node.theta += node.speed;



let x =
radius *
Math.sin(node.phi) *
Math.cos(node.theta);



let y =
radius *
Math.cos(node.phi);



let z =
Math.sin(node.phi) *
Math.sin(node.theta);




projected.push({

x:center.x+x,

y:center.y+y,

z:z,

index:index

});



});






/* Network Connections */


for(let i=0;i<projected.length;i++){


for(let j=i+1;j<projected.length;j++){


let dx =
projected[i].x-
projected[j].x;


let dy =
projected[i].y-
projected[j].y;



let distance =
Math.sqrt(
dx*dx+
dy*dy
);



if(distance<45){


ctx.beginPath();


ctx.moveTo(
projected[i].x,
projected[i].y
);


ctx.lineTo(
projected[j].x,
projected[j].y
);



ctx.strokeStyle=
"rgba(0,184,255,.15)";


ctx.stroke();



}


}


}







/* Moving Data Packets */


packets.forEach(packet=>{


packet.progress += packet.speed;


if(packet.progress>1){

packet.progress=0;

}



let point =
projected[
packet.node
];



if(point){


ctx.beginPath();


ctx.arc(

point.x,

point.y,

5,

0,

Math.PI*2

);



ctx.fillStyle=
"#00FFAA";


ctx.shadowBlur=20;


ctx.shadowColor=
"#00FFAA";


ctx.fill();



ctx.shadowBlur=0;


}



});







/* Nodes */


projected.forEach(point=>{


ctx.beginPath();


ctx.arc(

point.x,

point.y,

point.z>0 ? 3.5 : 2,

0,

Math.PI*2

);



ctx.fillStyle =
point.z>0 ?

"#00B8FF":

"rgba(0,184,255,.35)";



ctx.shadowBlur=15;

ctx.shadowColor=
"#00B8FF";


ctx.fill();


ctx.shadowBlur=0;



});



requestAnimationFrame(drawGlobe);


}


drawGlobe();


}


/* ===============================
   STAT COUNTERS
================================ */



function animateCounter(
element,
target,
duration
){


let start = 0;


let step =
target / (duration/20);



let timer =
setInterval(()=>{


start += step;



if(start >= target){


start = target;


clearInterval(timer);


}



element.innerText =
Math.floor(start).toLocaleString();



},20);



}





const threat =
document.getElementById(
"threatCount"
);



const emails =
document.getElementById(
"emailCount"
);



const urls =
document.getElementById(
"urlCount"
);




if(threat){

animateCounter(
    threat,
    parseInt(threat.innerText),
    2000
);

}


if(emails){

animateCounter(
    emails,
    parseInt(emails.innerText),
    2000
);

}


if(urls){

animateCounter(
    urls,
    parseInt(urls.innerText),
    2000
);

}





/* ===============================
   THREAT FEED ANIMATION
================================ */


const feed =
document.querySelector(
".feed-box"
);



if(feed){


setInterval(()=>{


let first =
feed.firstElementChild;



feed.appendChild(first);



},3000);



}




});