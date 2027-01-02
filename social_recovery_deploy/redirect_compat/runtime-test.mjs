import {GitHub as Original} from "./github-original.mjs";
import {AuditGitHub} from "./audit.mjs";
const check=(value,label)=>{if(!value)throw new Error(label)};
const syntheticToken="fixture-only-no-credential";
export default {
 async test() {
  // Actual workerd, fixed old compatibility date, and mock outbound service
  // configured in runtime.capnp: no network escape or real token.
  let unsupported=false;
  try{new Request("https://api.github.com/user",{redirect:"error"})}catch(e){unsupported=e instanceof TypeError}
  check(unsupported,"old date rejects Request redirect:error");
  let rejected;
  try{await new Original(syntheticToken).get("/user")}catch(e){rejected=e}
  check(rejected?.code==="github-read-transport"&&rejected?.diagnostic?.stage==="transport"&&rejected?.diagnostic?.httpStatus===null,"actual old request reproduces pre-response transport failure");
  const audit=new AuditGitHub(syntheticToken);
  const user=await audit.get("/user");
  check(user?.id===12345&&user?.login==="fixture-user","patched manual GET gets local 200");
  for(const status of [301,302,303,307,308]){
   let error;
   try{await audit.get("/fixture-redirect-"+status)}catch(e){error=e}
   check(error?.code==="github-read-unavailable"&&error?.diagnostic?.stage==="http"&&error?.diagnostic?.httpStatus===status,"redirect visible but not followed");
  }
  let denied;
  try{await audit.request("/user",{method:"POST",body:{fixture:true}})}catch(e){denied=e}
  check(denied?.code==="audit-http-write-disabled","GET-only guard preserved");
  console.log("Native workerd old compatibility reproduces old transport failure; exact patched request gets 200, rejects all 5 redirects, and denies POST.");
 }
};
