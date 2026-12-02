"""The other side of tests/interop.sh : c104, over lib60870 (an independent
IEC 60870-5-104 implementation, MZ Automation).

  peer.py server PORT   a c104 station (common address 7) at 127.0.0.1:PORT
  peer.py client PORT   c104 as the controlling station of the package's
                        simulator (common address 7)
"""
import sys
import time

import c104


def check(ok, what):
    print(('[PASS] ' if ok else '[FAIL] ') + what, flush=True)


def server(port):
    srv = c104.Server(ip='127.0.0.1', port=port)
    st = srv.add_station(common_address=7)
    f = st.add_point(io_address=1001, type=c104.Type.M_ME_NC_1)
    f.value = 253.125
    sc = st.add_point(io_address=1002, type=c104.Type.M_ME_NB_1)
    sc.value = c104.Int16(-1234)
    sp = st.add_point(io_address=1004, type=c104.Type.M_SP_NA_1)
    sp.value = True
    tf = st.add_point(io_address=1006, type=c104.Type.M_ME_TF_1)
    tf.value = 21.5
    got = {}

    def on_cmd(point: c104.Point, previous_info: c104.Information, message: c104.IncomingMessage) -> c104.ResponseState:
        got[point.io_address] = point.value
        print('commande %d = %r' % (point.io_address, point.value), flush=True)
        return c104.ResponseState.SUCCESS
    sp_cmd = st.add_point(io_address=6001, type=c104.Type.C_SE_NC_1)
    sp_cmd.on_receive(callable=on_cmd)
    sc_cmd = st.add_point(io_address=6002, type=c104.Type.C_SC_NA_1)
    sc_cmd.on_receive(callable=on_cmd)
    srv.start()
    print('ready', flush=True)
    t0 = time.time()
    changed = False
    while time.time() - t0 < 60:
        time.sleep(0.2)
        if not changed and srv.has_active_connections and time.time() - t0 > 3:
            f.value = 260.5
            f.transmit(cause=c104.Cot.SPONTANEOUS)
            changed = True
            print('spontaneous sent', flush=True)
        if 6001 in got and 6002 in got:
            check(abs(got[6001] - 240.5) < 1e-6 and bool(got[6002]), 'the c104 station executed the commands : setpoint %r, single %r' % (got[6001], got[6002]))
            time.sleep(1)
            break
    srv.stop()


def client(port):
    cl = c104.Client(tick_rate_ms=50, command_timeout_ms=3000)
    con = cl.add_connection(ip='127.0.0.1', port=port, init=c104.Init.ALL)
    st = con.add_station(common_address=7)
    pts = {1001: c104.Type.M_ME_NC_1, 1002: c104.Type.M_ME_NB_1, 1004: c104.Type.M_SP_NA_1, 1006: c104.Type.M_ME_TF_1}
    p = {k: st.add_point(io_address=k, type=t) for k, t in pts.items()}
    cmd = st.add_point(io_address=6001, type=c104.Type.C_SE_NC_1)
    bad = st.add_point(io_address=7777, type=c104.Type.C_SE_NC_1)
    cl.start()
    for _ in range(100):
        if con.is_connected:
            break
        time.sleep(0.1)
    check(con.is_connected, 'c104 connects to the simulator (STARTDT)')
    ok = con.interrogation(common_address=7, cause=c104.Cot.ACTIVATION, qualifier=c104.Qoi.STATION, wait_for_response=True)
    time.sleep(1)
    v = {k: x.value for k, x in p.items()}
    check(ok and abs(v[1001] - 253.125) < 1e-4 and int(v[1002]) == -1234 and bool(v[1004]) and abs(v[1006] - 21.5) < 1e-4,
          'c104 interrogation of the simulator : float, scaled, single point, time-tagged float %r' % (v,))
    tt = p[1006].recorded_at
    check(tt is not None and abs(tt.timestamp() - time.time()) < 120, 'c104 reads the CP56 time tag of the simulator : %s' % tt)
    cmd.value = 240.5
    r = cmd.transmit(cause=c104.Cot.ACTIVATION)
    check(bool(r), 'c104 sends a float setpoint : confirmed by the simulator')
    bad.value = 1.0
    r2 = bad.transmit(cause=c104.Cot.ACTIVATION)
    check(not r2, 'c104 command to an unknown address : refused by the simulator')
    print('done', flush=True)
    time.sleep(1)
    cl.stop()


if __name__ == '__main__':
    {'server': server, 'client': client}[sys.argv[1]](int(sys.argv[2]))
