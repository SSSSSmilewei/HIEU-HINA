# Lecture 20: Peer-to-Peer: Bitcoin

> This page is adapted from the official MIT 6.5840 lecture notes (© MIT, Robert Morris / Frans Kaashoek), for non-commercial study within the HIANA association only. Read the assigned paper alongside this page.

The paper for this lecture is *Bitcoin: A Peer-to-Peer Electronic Cash System*, by Satoshi Nakamoto (2008).

## Why This Paper?

Bitcoin solves a problem that seemed obviously impossible. The system is built entirely on a collection of untrusted participants: you don't know who they are, and some of them are certain to be corrupt. Yet Bitcoin is secure enough for real financial transactions. Along the way the design contains some very clever ideas, which is why this paper is worth reading closely.

The paper ties together threads from earlier lectures: the signed, hash-linked log of SUNDR, and the consensus problem that Raft solved for crash failures. Here the same problem reappears in its hardest form — the participants may actively cheat, and no one even knows the membership of the group.

## Relation to SUNDR

Bitcoin is related to the SUNDR straw man from Lecture 19: a log of signed operations, linked by cryptographic hashes, where agreement on the log yields agreement on the state. In both designs, forks are a key danger. But unlike SUNDR, Bitcoin automatically resolves forks — the participants converge back to a single agreed history without any central authority.

## The Key Danger: Double Spending

The key danger in a decentralized payment system is double spending: the same coin being paid to two different people. We will use this notation throughout:

```
pub(new): public key of new owner
H(prev):  cryptographic hash of this coin's previous transaction record
sig(old): signature over this transaction by previous owner's private key
```

Start with a simple (and broken) transaction-chain scheme. X has previously paid a coin to Y, so the log so far contains:

```
T6: pub(X), ...
T7: pub(Y), H(T6), sig(X)
```

Now Y buys a sandwich from Z and pays with this coin. Z sends a public key to Y, and Y creates a new transaction and signs it:

```
T8: pub(Z), H(T7), sig(Y)
```

Y sends transaction T8 to Z. Z verifies T8:

```
really pub(Z)
T7 exists, hash is correct
T8's sig(Y) verifies using T7's pub(Y):
  verify(T8, T8.sig(), T7.pub()) == ok
```

If all of these checks pass, Z gives the sandwich to Y.

Note that Bitcoin only records transactions — not coins, not accounts, not balances. Z's "balance" is the set of unspent transactions for which Z knows the private key. The "identity" of a coin is (the hash of) its most recent transaction.

So the "coins" never exist as separate objects: what changes hands is the right to sign the next transaction that spends a given previous transaction — the hash H(prev) is what threads each spend to the previous one.

Can anyone other than the owner spend a coin? Spending requires the current owner's private key to sign the next transaction. The danger here is that an attacker steals Z's private key, e.g. from a PC, a smartphone, or an online exchange. This is a serious problem in practice, and hard to solve well.

Can a coin's owner spend it twice in this scheme? Yes:

- Y creates two transactions for the same coin, Y→Z and Y→Q, both with H(T7);
- Y shows different transactions to Z and Q;
- both transactions look good, including signatures and hash;
- now both Z and Q will give sandwiches to Y.

Double-spending is the most fundamental problem that Bitcoin solves.

Why is double-spending possible in the simple scheme? Because Z and Q didn't know about the other transaction — each of them saw only one perfectly valid-looking spend.

A "public ledger" would reveal Y's double-spend. The requirements for such a ledger:

- publish a log of all transactions;
- ensure everyone sees the same log, in the same order;
- ensure no one can un-publish or modify a log entry;
- Z and Q only believe transactions seen in the log.

The result would be that Q sees that Y→Z is already in the log, and rejects Y→Q. But how could one create such a ledger, out of nothing but untrusted peers?

## The Bitcoin Peer Network

Lots of peer computers participate in the agreement protocol:

- each peer has a complete copy of the whole chain;
- each peer has TCP connections to a few other peers — a "mesh overlay";
- new chain blocks are flooded to all peers, by forwarding over TCP;
- proposed transactions are also flooded to all peers;
- flooding helps ensure all peers are aware of all transactions.

Anyone can run a Bitcoin peer, and there are currently tens of thousands of them. So some peers will be malicious. The design assumes the honest peers greatly outnumber the malicious ones.

The network is deliberately open — anyone can join without permission — which is why Bitcoin is called a "permissionless" system: there is no membership list to check and no authority to appeal to; the protocol itself has to tolerate whoever shows up.

## The Bitcoin Block Chain

The block chain contains all transactions on all coins, so that double-spending will be visible to everyone. Each block contains:

- H(prevblock), the hash of the previous block;
- a reward transaction;
- a list of transactions (pub, H, sig);
- a "nonce";
- the block creation time (a wall-clock timestamp).

Note that the block itself is not signed! A new block is created about every 10 minutes, containing the transactions since the previous block. The payee believes a transaction when it is seen in the block chain — not before.

Because each block names the hash of what its creator believed was the previous block, every block implicitly commits to the whole chain back to the origin. There is a unique and agreed-on sequence of blocks leading up to each block — but the blocks could in principle form a tree with several forks, rather than a single chain.

## Mining and Proof-of-Work

Who creates each new block? This is "mining" via "proof-of-work". The requirement is that H(block) has N leading zeros, and each peer tries random nonce values until this works out.

Trying one nonce is fast, but most nonces won't work. It's like flipping a zillion-sided coin until it comes up heads: each flip has an independent small chance of success. Mining a block is *not* a specific fixed amount of work — it is a lottery in which every hash attempt buys another ticket.

It would likely take one CPU months to create one block. But thousands of peers are working on the problem at the same time, such that the average time for the first peer to find a valid nonce is about 10 minutes — though the variance is high. The winner floods the new block to all peers.

How does a Y→Z transaction work with the block chain? Suppose all peers know the chain up to ...←B5, and are mining block B6 (trying different nonces). Y sends the Y→Z transaction to the peers, which flood it. Peers buffer the transaction until B6 is computed. The peers that heard Y→Z include it in the next block they mine. So eventually the chain is ...←B5←B6←B7, where B7 includes Y→Z.

## Forks

Could there be *two* different successors to B6? Yes:

1. two peers find nonces at about the same time, or
2. the network is slow, and a second block is found before the first is flooded to all peers.

Two simultaneous blocks will in any case be different — the miners know about slightly different sets of new transactions, and so on. If there are two successors, the block chain temporarily forks: peers mine a successor to whichever block they heard first, but switch to the longer chain if they hear one.

Forks matter because they cause disagreement about which transactions are real, and they waste miners' time. This is also why the 10-minute interval is so much larger than the time it takes to flood a block to all peers: the point is to minimize the chance of two peers finding new blocks at about the same time, before each has heard of the other's block.

How is a fork resolved?

- Each peer initially believes the first new (and valid) block it sees, and tries to mine a successor.
- If more peers saw Bx than By, more will mine for Bx, so Bx's successor is likely to be created first.
- Even if the split is exactly half-and-half, one fork is likely to be extended first, since there is significant variance in mining time.
- Peers switch to the longest fork once they see it, so the longer fork gets more mining power extending it, and agreement on a block tends to be re-enforced.

The dynamics form a positive feedback loop: the fork that is extended first attracts more mining power, which makes it grow faster, which attracts still more — so short-lived forks tend to die quickly rather than linger.

What about the transactions in the abandoned fork? Most will be in both forks, but some may be in just the abandoned fork — they appear, then disappear!

What if Y→Z ends up in an abandoned transient fork? That might allow Y to double-spend: Z sees Y→Z; then it disappears; then Y can broadcast Y→Q. Thus:

- double spending is possible, due to forks;
- but a transient fork is highly likely to be resolved quickly;
- if Z sees Y→Z with a few blocks after it, it's very unlikely that it could be overtaken by a different fork containing Y→Q;
- if Z is selling a high-value item, Z should wait for a few blocks before shipping it;
- if Z is selling something cheap, maybe it's OK to wait just for some peers to see and validate Y→Z (even before Y→Z is in a block).

## Attacking the Chain: The 51% Attack

Could an attacker start a fork from an old block, containing Y→Q instead of Y→Z? Yes — but the fork must be *longer* in order for peers to accept it. Since the attacker's fork starts behind the main fork, the attacker must mine blocks *faster* than the total of all the other peers. With just one CPU, it will take months to create even a few blocks; by that time the main chain will be much longer, and no peer will switch to the attacker's shorter chain.

This is the "51% attack": if the attacker has more CPU power than all the honest Bitcoin peers put together, then the attacker can create the longest fork, everyone will switch to it, and the attacker can double-spend.

The honest-majority assumption is empirical, not a law of nature: in practice a large fraction of the mining compute power is controlled by a few cooperative pools, and such pools have at times come close to a majority.

One way to think about Bitcoin's proof-of-work mining is as a random choice over peers of who gets to choose which fork to extend — weighted by CPU power. If most participants are honest, they will re-inforce agreement on the longest fork. Random choice means a (small) attacker won't get many chances to try to switch agreement to a different fork. It's surprising that such a random choice is possible without knowing the participants' identities — or even how many there are!

## What Motivates Miners?

It is critical that there be many miners, to make 51% attacks harder. Each new block pays the miner a few newly created bitcoins — a reward. The block contains the public key that gets the new bitcoins, and this is the incentive for people to operate Bitcoin peers.

The hardness of the mining puzzle (the number of leading zeros) is automatically adjusted so that the average interval stays 10 minutes. The consequences:

- an arms race, since more hardware means more reward;
- special-purpose hardware;
- pools of miners that collaborate;
- energy waste.

Can't anyone just create new coins? In principle yes, but only the peer that first computes a proper nonce for the current last block gets the reward, and the amount of computation required is so large that a computer bought to mine will not pay for itself in newly created coins.

How is it possible to create reward money out of nothing? The rules are determined by the code in (a majority of) the peers: the peers all run code that honors the special reward transactions. There is no central bank — the consensus of the software itself defines what counts as valid money creation.

## Validation Checks

A peer that hears a new transaction checks:

- the previous transaction exists;
- no other transaction spends the same previous transaction;
- the signature is by the private key of the public key in the previous transaction;

and then adds the transaction to the list for the next block to mine.

A peer that hears a new block checks:

- the hash value has enough leading zeroes (i.e. the nonce is right — this proves the work);
- the previous block hash exists;
- all the transactions in the block are valid;

and switches to the new chain if it is longer than the current longest.

Z checks (the client does the above checks itself, or relies on a peer to do them):

- Y→Z is in a block;
- Z's public key / address is in the transaction;
- there are several more blocks in the chain.

(Lots of other stuff has to be checked as well — many details.)

## Discussion Questions

- Why an open / "permissionless" / decentralized peer structure?
- Why is it reasonable to assume that the majority of peers are honest?
- If one started a new Bitcoin-like cryptocurrency, with only a few peers, would it be reasonable to trust it?
- What transaction rate can Bitcoin support? 10 minutes × 1 MB blocks gives about 5 transactions per second; the credit card system handles about 5,000 per second.
- 10 minutes is annoying — could it be made much shorter?
- What would happen if I modified my copy of the Bitcoin software, e.g. to reduce the proof-of-work hardness?
- Could Bitcoin have been just a ledger without a new currency, e.g. with dollars as the currency? The currency part is pretty awkward: how would one incentivize miners? How would one transfer actual dollars?
- Why don't more people use Bitcoin for ordinary transactions? High fees; transactions are not reversible; the 10-minute delay; volatile value.
- Are transactions anonymous?
- How could one steal someone else's bitcoins?
- If I steal bitcoins, is it safe to spend them?
- What if the block format needs to be changed, especially if the new format wouldn't be acceptable to the previous software version? (A "hard fork".)
- How do peers find each other?
- What if a peer has been tricked into only talking to corrupt peers?
- What if a peer rejoins after a long period of disconnection?
- Why does it make sense for the mining reward to decrease over time?
- Is it a problem that there will be a fixed number of coins? What if the real economy grows (or shrinks)?
- Why do bitcoins have value? People seem willing to pay 76,000 US dollars per bitcoin (April 2026).
- If lots of miners join, will blocks be created at a higher rate?
- Can bitcoins be forged, i.e. a totally fake coin created?

## Weak Points in the Design

- Proof-of-work uses a lot of electricity.
- Too bad it's a new currency as well as a payment system.
- Transaction confirmation takes at least 10 minutes, or 60 minutes for high confidence.
- Flooding limits performance, and may be a point of attack.
- The maximum block size plus the 10-minute interval limits the maximum number of transactions per second.
- The system is vulnerable to a majority attack.
- It is not very anonymous.
- It is, however, anonymous enough to attract illegal activity.
- Users have trouble securing private keys.

## Key Ideas

Beyond the currency, the two ideas worth taking away from Bitcoin are:

- The block chain: a public, agreed-on ledger is a great idea.
- Mining is a clever way to resolve forks / ensure agreement.

Next week: BFT — another way to obtain security from possibly-insecure servers.

## References

- Bitcoin research overview (IEEE S&P 2015): https://www.ieee-security.org/TC/SP2015/papers-archived/6949a104.pdf
- Bitcoin Wiki, Script: https://en.bitcoin.it/wiki/Script
- Mastering Bitcoin, Chapter 8: https://www.oreilly.com/library/view/mastering-bitcoin/9781491902639/ch08.html

## Paper Reading Guide

- Focus on the transaction chain: each coin is a chain of transfers signed with digital signatures and identified by hash pointers — and notice why signatures alone cannot stop the owner from spending the same coin twice (the first point in the course FAQ).
- Follow the proof-of-work mechanism end to end: the nonce search, the automatic difficulty adjustment that keeps the average block interval at 10 minutes, and the longest-fork rule that resolves forks — proof-of-work is a random choice, weighted by CPU power, of who gets to decide which fork to extend.
- Note why Bitcoin defines its own currency: freshly created bitcoins are what motivate miners, which would be illegal with dollars; the FAQ points to "stablecoins" such as Tether as the dollar-denominated alternative.
- Pay attention to the 51% attack and the practical guidance that follows from it: for high-value payments the recipient should wait for several confirmation blocks, while for cheap purchases it may be enough that a few peers have seen and validated the transaction.
