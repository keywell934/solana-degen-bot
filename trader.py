     1|#!/usr/bin/env python3
     2|"""TRADER FINAL — Helius RPC. Scan boosted, trade within seconds."""
     3|import json, urllib.request, base64, time, sys, os
     4|from solders.keypair import Keypair
     5|from solders.transaction import VersionedTransaction
     6|import base58
     7|
     8|HELIUS_KEY = "YOUR_KEY_HERE"
     9|RPC = "https://mainnet.helius-rpc.com/?api-key=" + HELIUS_KEY
    10|USDC = 'YOUR_KEY_HERE'
    11|SOl_MINT = 'YOUR_KEY_HERE'
    12|JUP_QUOTE = 'https://api.jup.ag/swap/v1/quote'
    13|JUP_SWAP = 'https://api.jup.ag/swap/v1/swap'
    14|DEXSCREEN_BOOSTS = 'https://api.dexscreener.com/token-boosts/latest/v1?chain=solana'
    15|
    16|w = json.load(open('/home/ubuntu/.challenge_wallet.json'))
    17|kp = Keypair.from_bytes(base58.b58decode(w['private_key']))
    18|WALLET = str(kp.pubkey())
    19|
    20|def rpc(method, params):
    21|    req = urllib.request.Request(RPC, data=json.dumps(
    22|        {'jsonrpc':'2.0','id':1,'method':method,'params':params}).encode(),
    23|        headers={'Content-Type':'application/json'})
    24|    return json.loads(urllib.request.urlopen(req,timeout=30).read())
    25|
    26|def get_balance(mint):
    27|    result = rpc('getTokenAccountsByOwner', [WALLET,{'mint':mint},{'encoding':'jsonParsed'}])
    28|    for a in result.get('result',{}).get('value',[]):
    29|        return float(a['account']['data']['parsed']['info']['tokenAmount']['uiAmount'] or 0)
    30|    return 0
    31|
    32|def try_swap(input_mint, output_mint, amount, wrap_sol=False, label='SOL'):
    33|    t0 = time.time()
    34|    for slip in [500, 1000, 2000]:
    35|        url = f'{JUP_QUOTE}?inputMint={input_mint}&outputMint={output_mint}&amount={amount}&slippageBps={slip}'
    36|        try:
    37|            q = json.loads(urllib.request.urlopen(
    38|                urllib.request.Request(url, headers={'User-Agent':'M'}), timeout=8).read())
    39|            if 'error' in q: continue
    40|            route = [r['swapInfo']['label'] for r in q['routePlan']]
    41|            break
    42|        except: continue
    43|    else:
    44|        return {'error':'no route'}
    45|    
    46|    swap_data = {
    47|        'quoteResponse': q,
    48|        'userPublicKey': WALLET,
    49|        'wrapAndUnwrapSol': wrap_sol,
    50|        'dynamicComputeUnitLimit': True,
    51|        'prioritizationFeeLamports': 2000000,
    52|    }
    53|    resp = json.loads(urllib.request.urlopen(urllib.request.Request(
    54|        JUP_SWAP, data=json.dumps(swap_data).encode(),
    55|        headers={'Content-Type':'application/json'}), timeout=15).read())
    56|    
    57|    tx = VersionedTransaction.from_bytes(base64.b64decode(resp['swapTransaction']))
    58|    signed = VersionedTransaction(tx.message, [kp])
    59|    b64_tx = base64.b64encode(bytes(signed)).decode()
    60|    
    61|    result = rpc('sendTransaction', [b64_tx, {
    62|        'encoding':'base64','skipPreflight':True,'maxRetries':30,'preflightCommitment':'confirmed'
    63|    }])
    64|    
    65|    return {
    66|        'txid': result.get('result'),
    67|        'ms': int((time.time()-t0)*1000),
    68|        'error': result.get('error',{}).get('message'),
    69|        'route': route,
    70|        'method': label
    71|    }
    72|
    73|# ====== MAIN ======
    74|print("TRADER FINAL — Helius RPC")
    75|print("="*40)
    76|
    77|# 1. Balances
    78|sol = rpc('getBalance',[WALLET])['result']['value']/1e9
    79|usdc = get_balance(USDC)
    80|print(f"SOL: {sol:.4f} | USDC: ${usdc:.2f}")
    81|print()
    82|
    83|# 2. Scan boosted
    84|t0 = time.time()
    85|req = urllib.request.Request(DEXSCREEN_BOOSTS, headers={'User-Agent':'Mozilla/5.0'})
    86|boosts = json.loads(urllib.request.urlopen(req,timeout=10).read())
    87|scan_ms = int((time.time()-t0)*1000)
    88|
    89|# 3. Filter — pilih token with symbol yg bukan address panjang
    90|tokens = []
    91|for b in boosts:
    92|    mint = b.get('tokenAddress','')
    93|    if mint and len(mint) >= 32 and not mint.startswith('0x'):
    94|        tokens.append(mint)
    95|    if len(tokens) >= 5: break
    96|
    97|print(f"Scan {len(boosts)} tokens ({scan_ms}ms) → {len(tokens)} Solana")
    98|
    99|# 4. Trade
   100|for i, mint in enumerate(tokens):
   101|    sym = mint[:8]
   102|    print(f"\n[{i+1}/{len(tokens)}] {sym}...")
   103|    
   104|    # Try SOL first
   105|    result = try_swap(SOl_MINT, mint, int(0.0005*1e9), wrap_sol=True, label='SOL-0.0005')
   106|    
   107|    if result.get('error'):
   108|        print(f"  SOL: ✗ {result['error']}")
   109|        # Fallback USDC
   110|        if usdc >= 1 and i == 0:
   111|            result = try_swap(USDC, mint, 500000, label='USDC-0.50')
   112|            if result.get('error'):
   113|                print(f"  USDC: ✗ {result['error']}")
   114|                continue
   115|        else:
   116|            continue
   117|    
   118|    print(f"  {result['method']}: Broadcast {result['ms']}ms | {result['route']}")
   119|    txid = result['txid']
   120|    if not txid: continue
   121|    print(f"  TX: {txid}")
   122|    
   123|    # Confirm via Helius is fast
   124|    for c in range(10):
   125|        time.sleep(2)
   126|        tx_data = rpc('getTransaction',[txid,{'encoding':'json','YOUR_KEY_HERE':0}])
   127|        if tx_data.get('result'):
   128|            err = tx_data['result']['meta'].get('err')
   129|            if err is None:
   130|                bal = get_balance(mint)
   131|                print(f"  ✓ CONFIRMED! Slot: {tx_data['result']['slot']} | Bal: {bal}")
   132|                sys.exit(0)
   133|            else:
   134|                print(f"  ✗ FAILED: {err}")
   135|            break
   136|    else:
   137|        print(f"  ⏳ Not confirmed after 20s")
   138|
   139|print("\nDone.")
   140|