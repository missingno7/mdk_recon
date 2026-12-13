// Report containing functions and calls near compiler probes. No labels installed.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.Address;

public class WccMap extends GhidraScript {
    public void run() throws Exception {
        Address base = currentProgram.getImageBase();
        for (long r : new long[]{0x52783,0x5288b,0x68994,0x70320,0x70915,0x70973,
                                  0x70a42,0x70d6e,0x7dfd0,0x7f5b8,0x7f710,0x5562e}) {
            Address a = base.add(r);
            Function f = getFunctionContaining(a);
            if (f == null) { println("MAP missing " + a); continue; }
            println("MAP " + a + " " + getInstructionAt(a) + " in " + f.getEntryPoint()
                + " calls " + f.getCalledFunctions(monitor)
                + " called by " + f.getCallingFunctions(monitor));
        }
    }
}
