import sys,os,time,threading,traceback
if 'serve' in ' '.join(sys.orig_argv):
    def late():
        while not hasattr(sys.modules.get('amoeba.hub.calls'),'handle_call'): time.sleep(.01)
        import amoeba.hub.calls as C, amoeba.hub.view_calls as V, amoeba.hub.view_sign_in as W
        f=open(f"/tmp/lock-{os.getpid()}-{int(time.time())}.txt",'a',buffering=1)
        real=C.CALL_ORDER; loc=threading.local(); cur={}
        class L:
            def __enter__(s):
                real.acquire(); loc.b=time.monotonic(); loc.c=time.thread_time(); loc.n='?'; cur['h']=(threading.get_ident(),loc.b)
            def __exit__(s,*a):
                d=time.monotonic()-loc.b; cur.pop('h',None); f.write(f"H {loc.b:.3f} {d:.4f} {time.thread_time()-loc.c:.4f} {loc.n}\n"); real.release()
        l=L(); C.CALL_ORDER=l; V.CALL_ORDER=l; W.CALL_ORDER=l; rs=C._serve
        def serve(store,request,*a,**k): loc.n=request.name; return rs(store,request,*a,**k)
        C._serve=serve
        while True:
            time.sleep(.1); h=cur.get('h')
            if h and time.monotonic()-h[1]>.25:
                fr=sys._current_frames().get(h[0])
                if fr: f.write(f"S {time.monotonic()-h[1]:.2f} "+' < '.join(f"{x.name}:{x.lineno}" for x in reversed(traceback.extract_stack(fr)[-9:]))+"\n")
    threading.Thread(target=late,daemon=True).start()
