using Workerd = import "/workerd/workerd.capnp";
const config :Workerd.Config = (
 services = [
  (name = "native-test", worker = (
   compatibilityDate = "2026-01-01",
   globalOutbound = "fixture-origin",
   modules = [
    (name = "runtime-test.mjs", esModule = embed "runtime-test.mjs"),
    (name = "github-original.mjs", esModule = embed "github-original.mjs"),
    (name = "github.mjs", esModule = embed "github.mjs"),
    (name = "audit.mjs", esModule = embed "audit.mjs"),
    (name = "contract.mjs", esModule = embed "contract.mjs"),
    (name = "registry.mjs", esModule = embed "registry.mjs")
   ]
  )),
  (name = "fixture-origin", worker = (
   compatibilityDate = "2026-01-01",
   modules = [(name = "fixture-origin.mjs", esModule = embed "fixture-origin.mjs")]
  ))
 ]
);
