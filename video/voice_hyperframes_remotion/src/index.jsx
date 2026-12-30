import React from "react";
import {Composition, registerRoot} from "remotion";
import {AbsoluteFill, interpolate, useCurrentFrame} from "remotion";
const Intro=()=>{
 const f=useCurrentFrame();
 const y=interpolate(f,[0,70],[90,0],{extrapolateRight:"clamp"});
 const glow=.6+.2*Math.sin(f/9);
 return <AbsoluteFill style={{background:"linear-gradient(145deg,#071c24,#153b3a 55%,#d58c42)",fontFamily:"Georgia,serif",color:"#fff8e8",overflow:"hidden"}}>
 <svg viewBox="0 0 1920 1080" style={{position:"absolute",width:"100%",height:"100%"}}>
 <defs><radialGradient id="sun"><stop stopColor="#ffe7a0"/><stop offset="1" stopColor="#e78c45" stopOpacity="0"/></radialGradient></defs>
 <circle cx="1450" cy="260" r="310" fill="url(#sun)" opacity={glow}/>
 <path d="M0 850 Q500 690 930 850 T1920 800 V1080 H0Z" fill="#173f35"/>
 <g transform={"translate(960 "+(610+Math.sin(f/10)*5)+")"}>
 <ellipse cx="0" cy="160" rx="130" ry="45" fill="#061817" opacity=".35"/>
 <ellipse cx="0" cy="45" rx="102" ry="132" fill="#a75e36"/>
 <circle cx="0" cy="-95" r="112" fill="#b96c3d"/>
 <circle cx="-92" cy="-140" r="38" fill="#a75e36"/><circle cx="92" cy="-140" r="38" fill="#a75e36"/>
 <ellipse cx="-92" cy="-140" rx="20" ry="22" fill="#e5a18a"/><ellipse cx="92" cy="-140" rx="20" ry="22" fill="#e5a18a"/>
 <ellipse cx="-42" cy="-105" rx="18" ry="24" fill="#fff"/><ellipse cx="42" cy="-105" rx="18" ry="24" fill="#fff"/>
 <circle cx="-40" cy="-104" r="9" fill="#10201b"/><circle cx="44" cy="-104" r="9" fill="#10201b"/>
 <ellipse cx="0" cy="-45" rx="42" ry="28" fill="#f0c59a"/><path d="M-28 -39 Q0 -15 28 -39" stroke="#5b2b20" strokeWidth="7" fill="none"/>
 <path d={"M-85 45 Q-190 "+(-10+Math.sin(f/7)*24)+" -205 -100"} stroke="#a75e36" strokeWidth="34" strokeLinecap="round" fill="none"/>
 <path d={"M85 45 Q190 "+(-20-Math.sin(f/7)*24)+" 205 -120"} stroke="#a75e36" strokeWidth="34" strokeLinecap="round" fill="none"/>
 </g></svg>
 <div style={{position:"absolute",top:90,left:0,right:0,textAlign:"center",fontSize:30,letterSpacing:12,color:"#f7d89b"}}>A SORYNTH STORY</div>
 <div style={{position:"absolute",bottom:125,left:0,right:0,textAlign:"center",transform:"translateY("+y+"px)",fontSize:76,fontWeight:700,textShadow:"0 8px 28px #0009"}}>Milo Learns to Share</div>
 <div style={{position:"absolute",bottom:70,left:0,right:0,textAlign:"center",fontSize:25,letterSpacing:5,color:"#f5d9a6"}}>A LITTLE ACT OF KINDNESS</div>
 </AbsoluteFill>;
};
const Root=()=> <Composition id="StoryIntro" component={Intro} durationInFrames={96} fps={24} width={1920} height={1080}/>;
registerRoot(Root);