"""Re-run the onset region with the second EM extraction and the same Y1K parts."""
import receiver_test as rx
def tests():
    for cap in (0,1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2,3,5):
        yield 'coarse',1,cap,50,50,5,{}
if __name__=='__main__':
    a=rx.circuit.index('* 50 ohm S fit')
    b=rx.circuit.index('Tcable jack')
    assert rx.circuit[a:b]==(rx.here/'sma0.16.inc').read_text()
    rx.circuit=rx.circuit[:a]+(rx.here/'sma0.2.inc').read_text()+rx.circuit[b:]
    rx.report(list(tests()),'mesh')
