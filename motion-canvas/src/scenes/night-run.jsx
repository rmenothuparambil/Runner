import {Circle, Rect, Line, Txt, makeScene2D} from '@motion-canvas/2d';
import {all, createRef, easeInOutCubic, waitFor} from '@motion-canvas/core';
export default makeScene2D(function* (view) {
  view.fill('#09172c');
  const moon=createRef(), runner=createRef(), title=createRef(), hills=createRef();
  view.add(<>
    <Circle ref={moon} x={390} y={-210} size={125} fill={'#ffe5a3'} shadowColor={'#ffe5a3'} shadowBlur={45}/>
    <Rect ref={hills} x={0} y={260} width={1600} height={280} radius={140} fill={'#234b3b'}/>
    <Circle ref={runner} x={-600} y={230} size={84} fill={'#e6a16c'}/>
    <Txt ref={title} y={390} text={'THE NIGHT RUN'} fontSize={56} letterSpacing={8} fill={'#fff0d2'} opacity={0}/>
  </>);
  yield* all(
    runner().position.x(600, 8, easeInOutCubic),
    runner().rotation(360, 8),
    moon().position.y(-260, 10),
    hills().position.x(-180, 10),
    waitFor(7.4),
    title().opacity(1, 1.6),
  );
});