export default {async fetch(request) {
 const url=new URL(request.url);
 if(url.origin!=="https://api.github.com"||request.method!=="GET"||request.headers.get("authorization")!=="Bearer fixture-only-no-credential")throw new Error("unexpected outbound fixture request");
 if(url.pathname==="/user")return Response.json({id:12345,login:"fixture-user"});
 const status=Number(url.pathname.slice("/fixture-redirect-".length));
 if(/^\/fixture-redirect-(301|302|303|307|308)$/.test(url.pathname))return new Response(null,{status,headers:{location:"https://redirect-should-never-be-contacted.invalid/"}});
 throw new Error("unapproved outbound fixture destination");
}};
