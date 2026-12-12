// Export PE function ranges and instruction starts for the AUTO census.
// @category MDK
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.AddressRange;
import java.io.*;

public class ExportMdk extends GhidraScript {
    public void run() throws Exception {
        try (PrintWriter out = new PrintWriter(getScriptArgs()[0], "UTF-8")) {
            out.println("sha256," + currentProgram.getExecutableSHA256());
            for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
                monitor.checkCancelled();
                for (AddressRange r : f.getBody().getAddressRanges()) {
                    out.println("F," + f.getEntryPoint() + "," + r.getMinAddress() + "," + r.getMaxAddress());
                }
            }
            for (Instruction i : currentProgram.getListing().getInstructions(true)) {
                out.println("I," + i.getAddress() + "," + i.getLength());
            }
            if (out.checkError()) throw new IOException("incomplete export");
        }
    }
}
