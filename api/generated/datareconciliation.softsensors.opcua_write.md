> Write {node_id: value} to an OPC UA server and report each write, e.g. opcua_write("opc.tcp://host:4840", {"ns=2;s=QI101.PV": 0.183, "ns=2;s=QI101.VALID": True}).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.opcua_write.html

# datareconciliation.softsensors.opcua_write

datareconciliation.softsensors.opcua_write(*endpoint*, *values*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/deploy.html#opcua_write)

Write `{node_id:value}` to an OPC UA server and report each write, e.g. `opcua_write("opc.tcp://host:4840",{"ns=2;s=QI101.PV":0.183,"ns=2;s=QI101.VALID":True})`.

The OPC UA type follows the Python type (bool -> Boolean, int -> Int64, float -> Double) and must match the data type of the node; give `(value,"Float")` to name another type. Every node is written separately, and the result maps node ids to `"ok"` or the error message, so a partly failed write is visible; nothing is retried. Uses the synchronous client of `asyncua` (`pipinstallasyncua`). Authentication, certificates and the write permission of the nodes are configured on the server; in production they are not optional.
