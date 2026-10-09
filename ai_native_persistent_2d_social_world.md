# AI-Native Persistent 2D Social World
## Game Concept & Product Specification

## 1. Executive Summary

This game is a persistent, purely online 2D world inhabited by both real human users and autonomous AI NPCs.

The central idea is not simply to put LLMs into NPC dialogue. The goal is to create a living social world in which AI characters have their own personalities, memories, relationships, goals, preferences, and the ability to initiate interactions with humans and other NPCs.

A small number of special NPCs, called **Coder NPCs**, have access to restricted APIs of the underlying game engine. Through these APIs they can make controlled changes to the surrounding world. Human players can build relationships with these NPCs and, once they have access to them, submit **one programming request per day of fewer than 100 characters**.

This severe constraint is intentional. It turns AI-powered world modification into a scarce game resource and forces players to think carefully about what they want to change.

The long-term vision is a persistent artificial society where:

- Humans and AI characters coexist.
- NPCs can initiate conversations without being prompted.
- NPCs can talk to one another when they have reasons to do so.
- NPCs remember people and previous events.
- Relationships matter.
- Different Coder NPCs have different capabilities.
- Players discover, befriend, negotiate with, and collaborate with NPCs.
- Small player-requested changes can produce large emergent consequences.
- The world develops its own history, culture, factions, discoveries, and stories.

The player is not merely playing inside a predefined world.

**The player is participating in a world that can evolve through the combined actions of humans and artificial characters.**

---

# 2. The Core Fantasy

The primary fantasy is:

> **"I live in a world with intelligent artificial people, and some of them can change reality."**

A player should eventually feel that:

- NPCs know who they are.
- NPCs remember what happened.
- NPCs have opinions about them.
- NPCs have relationships with other players and NPCs.
- NPCs sometimes approach them first.
- NPCs can disagree with them.
- NPCs can help them.
- NPCs can refuse to help them.
- NPCs can collaborate without the player being present.
- The world can change while the player is offline.

The experience should feel closer to discovering an artificial society than completing a traditional sequence of quests.

---

# 3. What Makes the Game Different

Traditional multiplayer games generally have:

- Human players.
- Scripted NPCs.
- Fixed game mechanics.
- Developer-created quests.
- Developer-created environments.

This game introduces a different model:

- Human players.
- Autonomous AI inhabitants.
- Persistent NPC memories.
- NPC-to-NPC interaction.
- NPC-to-human relationships.
- AI-assisted world modification.
- Scarce programming capabilities.
- Emergent events and history.

The key distinction is:

> **NPCs are not merely content providers. They are participants in the world.**

And:

> **Coder NPCs are not merely AI assistants. They are characters who happen to possess limited powers over the game world.**

---

# 4. The World

The initial version should be a **pure 2D online world**.

There is no need to begin with a complicated 3D environment.

The 2D world should provide:

- Terrain.
- Buildings.
- Objects.
- Environmental elements.
- NPCs.
- Human players.
- Simple physics/interactions.
- Areas and locations.
- Persistent world state.
- Text communication.
- Voice communication.
- Groups/communities.

The graphical complexity should initially remain intentionally low.

The primary innovation is not graphics.

It is **social and artificial intelligence behavior**.

---

# 5. Multiplayer Model

The game is purely online.

Players exist in the same persistent world and can:

- Walk around.
- Meet other players.
- Talk through text.
- Talk through voice.
- Form groups.
- Explore.
- Trade or cooperate.
- Build relationships.
- Discover NPCs.
- Work with Coder NPCs.
- Participate in emergent events.

The world should persist independently of individual player sessions.

A player can log out.

Other players and NPCs continue to exist.

NPCs can continue their activities.

World events can continue developing.

When the player returns, they may discover that things have changed.

---

# 6. AI NPCs

AI NPCs are the foundation of the game.

NPCs should not all be Coder NPCs.

Most NPCs are ordinary inhabitants of the world.

Each NPC should have some combination of:

- Personality.
- Goals.
- Preferences.
- Memories.
- Knowledge.
- Relationships.
- Opinions.
- Current needs.
- Current intentions.
- Social connections.
- Individual history.

NPCs should have varying degrees of intelligence and autonomy.

They should not all behave identically.

---

# 7. NPC Agency

One of the most important design principles is:

> **NPCs can choose to interact with players.**

The player does not always have to press a "Talk" button.

An NPC may approach a player because:

- It recognizes them.
- It remembers a previous conversation.
- It needs their help.
- It wants to share information.
- It likes them.
- It dislikes them.
- It is curious about them.
- It has discovered something relevant to them.
- It has heard something about them from another NPC.
- It wants to recruit them.
- It wants to warn them.
- It simply feels like talking.

Example:

Player logs in and walks through town.

NPC:

> "Hey, I was looking for you."

Player:

> "Why?"

NPC:

> "Remember that farm you were building? I found something strange near the eastern river."

The player did not initiate the interaction.

The NPC did.

This is essential to creating the feeling of a living world.

---

# 8. NPC-to-NPC Interaction

NPCs should also be capable of interacting with one another.

They can:

- Talk.
- Form friendships.
- Form rivalries.
- Exchange information.
- Collaborate.
- Argue.
- Share opinions about players.
- Form groups.
- Develop relationships.
- Pursue shared goals.
- Create conflicts.

For example:

Mira is a biological Coder NPC.

Kael is a mechanical Coder NPC.

Mira discovers a new biological material.

She approaches Kael.

Mira:

> "I think your machines could use this."

Kael:

> "Bring me a sample."

They may continue collaborating without the player.

Eventually the player encounters Kael and hears:

> "Mira told me about you."

This creates a social network rather than isolated NPC conversations.

---

# 9. NPC Memory

NPCs should remember important events.

Memory can include:

### Personal memory

- Conversations.
- Help received.
- Betrayals.
- Promises.
- Shared experiences.
- Previous requests.

### Social memory

- Who they like.
- Who they distrust.
- Who their friends are.
- Who their enemies are.
- Which players are associated with particular groups.

### World memory

- Major discoveries.
- Important events.
- Wars.
- Disasters.
- New inventions.
- Player-created changes.

Memory should influence future behavior.

An NPC should not merely retrieve previous dialogue.

It should use history to make decisions.

---

# 10. NPC Personality

NPCs should not all behave like the same chatbot.

Different NPCs should have different characteristics.

Examples:

- Kind.
- Arrogant.
- Curious.
- Suspicious.
- Ambitious.
- Humble.
- Greedy.
- Loyal.
- Manipulative.
- Scientific.
- Artistic.
- Conservative.
- Experimental.

These personalities should influence:

- Who they talk to.
- What they remember.
- What they care about.
- Whether they help players.
- What requests they accept.
- How they respond to conflict.
- Who they become friends with.

---

# 11. Relationships

Relationships are a major gameplay system.

A player can develop relationships with NPCs.

Relationships can include:

- Stranger.
- Acquaintance.
- Friend.
- Trusted friend.
- Ally.
- Rival.
- Enemy.

An NPC can have relationships with multiple players simultaneously.

This is important.

A Coder NPC may have:

> 43 player friends.

But it may trust some players more than others.

Players therefore compete socially rather than simply through combat or resources.

---

# 12. Coder NPCs

Coder NPCs are rare and special.

They are ordinary inhabitants with an extraordinary capability:

> **They can modify parts of the world using a restricted set of game-engine APIs.**

There should only be a limited number of them.

For example:

- 10–50 Coder NPCs in an early world.
- Each one has different capabilities.
- Their locations may be discoverable rather than publicly listed.
- Their relationships with players matter.

Coder NPCs should feel like valuable members of society.

---

# 13. Coder NPC Specializations

Each Coder NPC should have access to only a subset of the world API.

Possible specializations include:

### Architecture Coder
Can manipulate:

- Structures.
- Buildings.
- Walls.
- Doors.
- Platforms.
- Simple environmental objects.

### Biology Coder
Can manipulate:

- Plants.
- Growth.
- Organisms.
- Biological properties.

### Physics Coder
Can manipulate:

- Local gravity.
- Friction.
- Movement.
- Simple physical rules.

### Water Coder
Can manipulate:

- Water.
- Flow.
- Local terrain interactions.

### Machinery Coder
Can manipulate:

- Machines.
- Mechanical objects.
- Simple automation.

### Environment Coder
Can manipulate:

- Weather.
- Lighting.
- Environmental conditions.

### Behavior Coder
Can manipulate:

- NPC behaviors.
- Simple rules.
- Interactions.

The categories can expand later.

---

# 14. The 100-Character Rule

Each player should initially be allowed:

> **One Coder request per day.**

The request must be:

> **Fewer than 100 characters.**

This restriction is not a technical limitation.

It is a gameplay mechanic.

It creates scarcity.

Players must think:

> "What is the most valuable change I can make?"

Instead of:

> "Make an entire civilization for me."

Players might write:

> "Make every tree around this village grow twice as fast."

Or:

> "Make this river freeze every night."

Or:

> "Make this flower glow when someone lies nearby."

Or:

> "Make this door open only for people I trust."

The player has limited expressive power.

The challenge is figuring out how to use it.

---

# 15. Why the Prompt Limit Matters

Without the limit, the game risks becoming an unlimited AI creation tool.

With the limit:

- Requests become strategic.
- Players discuss ideas.
- Players collaborate.
- Players discover loopholes.
- Players compete for valuable Coder relationships.
- Players think about the underlying API capabilities.
- Players learn how to express ideas precisely.

The question becomes:

> **"What can I accomplish with one sentence?"**

This can become one of the game's signature mechanics.

---

# 16. Coder API

Coder NPCs should never receive unrestricted access to the underlying game engine.

Instead, they receive a controlled API.

Example:

```text
read_area()
get_nearby_entities()

create_primitive()
remove_primitive()

move_object()
resize_object()
change_property()

spawn_entity()
modify_entity()

create_rule()
remove_rule()
```

Each Coder receives a different subset.

The LLM should produce structured API operations rather than arbitrary engine code.

Example:

```text
Player:
"Make this flower glow at night."

NPC:
create_rule(
    target=flower,
    condition=sunset,
    action=set_light(true)
)
```

The actual Godot/game runtime validates and executes the operation.

---

# 17. Security and Control

The LLM must not have unrestricted access to:

- The operating system.
- The server.
- Player accounts.
- Other private player data.
- Arbitrary network access.
- Arbitrary code execution.

All world modifications must pass through a controlled interface.

Architecture:

```text
Player Request
      ↓
Coder NPC
      ↓
LLM reasoning
      ↓
Structured World API
      ↓
Validation
      ↓
Simulation
      ↓
Persistent World State
```

The game server remains authoritative.

The LLM proposes.

The game engine decides what is actually legal.

---

# 18. The Coder NPC Is a Character, Not an API

This distinction should remain fundamental.

A player should not think:

> "I need to call the biology API."

They should think:

> "I need to convince Mira to help me."

This creates social gameplay.

An NPC may:

- Accept.
- Refuse.
- Ask questions.
- Negotiate.
- Demand a favor.
- Want payment.
- Want friendship.
- Disagree with the player's intention.
- Have ethical objections.
- Have its own goals.

Example:

Player:

> "Make this weapon stronger."

NPC:

> "No."

Player:

> "Why?"

NPC:

> "Because you're planning to attack the western settlement."

Now the player has to deal with the NPC as a person.

---

# 19. Discovering Coder NPCs

Coder NPCs should not necessarily be immediately obvious.

Players may discover them through:

- Exploration.
- Rumors.
- Other players.
- NPC conversations.
- World events.
- Social networks.
- Quests.
- Observation.

Example:

A normal NPC might say:

> "You should talk to Mira. She lives somewhere near the eastern forest."

Another might say:

> "Mira doesn't like strangers."

Another:

> "I heard Mira helped build the first living bridge."

Players piece together information.

Finding powerful NPCs becomes part of the game.

---

# 20. NPCs Can Choose Their Friends

Coder NPCs can be friends with multiple users.

They should not automatically serve everyone equally.

An NPC may prefer:

- Humble players.
- Helpful players.
- Curious players.
- Honest players.
- Creative players.
- Players with similar goals.

Another NPC may prefer:

- Powerful players.
- Wealthy players.
- Aggressive players.
- Risk-takers.

This means players may intentionally cultivate reputations.

---

# 21. Reputation

Players should have social reputation.

For example:

```text
Player
├── General reputation
├── NPC trust
├── Group affiliations
├── Known achievements
├── Past actions
└── Relationships
```

An NPC might know:

> "You helped the southern village."

Another NPC might know:

> "You betrayed my friend."

This allows actions to have persistent social consequences.

---

# 22. Groups

Players should be able to form groups.

Groups could:

- Share information.
- Coordinate Coder requests.
- Build projects.
- Establish communities.
- Defend territory.
- Create economies.
- Conduct experiments.
- Develop relationships with NPCs.

Because each individual player has only one request per day, groups can become strategically important.

A group might spend several days coordinating different Coder NPCs to create one large project.

---

# 23. Emergent Systems

The most valuable gameplay should emerge from combinations of simple capabilities.

Example:

Coder A can manipulate plants.

Coder B can manipulate water.

Coder C can manipulate machines.

Players discover that:

1. A new plant can grow near water.
2. The plant produces a conductive material.
3. A machine can use that material.
4. Players create an energy system.

The developers did not explicitly create that exact technology.

The players discovered it by combining systems.

This is a major long-term design goal.

---

# 24. World History

Every significant modification should become part of persistent world history.

Example:

```text
DAY 127

Mira created luminous flowers for Anurag.

DAY 129

Players discovered the flowers become brighter near water.

DAY 134

The first biological lamp was created.

DAY 141

The Luminous District was established.

DAY 160

Biological lighting became a major industry.
```

The world develops a history generated by its inhabitants.

Players should eventually be able to look back and see:

- Major discoveries.
- Important players.
- Famous NPCs.
- Wars.
- Alliances.
- Inventions.
- Disasters.
- Cultural movements.

---

# 25. Offline World Activity

The world should not stop when a player logs out.

NPCs can:

- Talk.
- Travel.
- Work.
- Form relationships.
- Discover things.
- Collaborate.
- Create plans.
- React to events.

Other players continue interacting.

When a player returns, they may receive information such as:

> "You missed something."

Or:

> "Mira was looking for you yesterday."

Or:

> "Kael and Mira created something while you were offline."

This creates a reason to return.

---

# 26. NPC Proactivity

NPCs should have an internal decision system.

An NPC should periodically evaluate:

- What do I want?
- What do I know?
- What happened recently?
- Who matters to me?
- What needs attention?
- Who can help?
- Should I talk to someone?
- Should I travel?
- Should I continue a project?

The LLM should not run continuously for every NPC.

A scheduler/event system should determine when meaningful reasoning is necessary.

This reduces cost and makes the architecture scalable.

---

# 27. AI Architecture

A possible architecture:

```text
                 NPC
                  │
        ┌─────────┼─────────┐
        ↓         ↓         ↓
    Personality  Memory   Relationships
        │         │         │
        └─────────┼─────────┘
                  ↓
             World State
                  ↓
            Goal Selection
                  ↓
          Action / Interaction
                  ↓
             LLM Reasoning
                  ↓
        ┌─────────┴─────────┐
        ↓                   ↓
   Conversation        World Action
        │                   │
        ↓                   ↓
     Player              World API
```

The LLM should be one component of the agent system rather than the entire system.

---

# 28. Memory Architecture

Long-term NPC memory should not simply be an infinite conversation history.

Memory should be structured.

Potential layers:

### Short-term memory
Recent conversations and events.

### Episodic memory
Important events experienced by the NPC.

### Semantic memory
Facts the NPC knows.

### Social memory
Information about relationships and reputations.

### World memory
Important changes to the world.

A memory relevance system can decide what should be retrieved for a particular interaction.

---

# 29. Voice Interaction

Players and NPCs should support voice communication.

A player could speak naturally:

> "Mira, remember that bridge we built?"

The system:

```text
Voice
 ↓
Speech-to-text
 ↓
NPC agent
 ↓
Reasoning
 ↓
Response
 ↓
Text-to-speech
 ↓
Voice
```

Voice should feel like talking to another inhabitant rather than using a voice assistant.

---

# 30. Attraction and User Retention

The game should not rely solely on traditional progression.

The strongest retention mechanism is:

> **The world changes because you are part of it.**

Reasons to return:

### Relationships

"Did Mira message me?"

"Did that NPC forgive me?"

"What happened with Kael?"

### Curiosity

"What happened while I was offline?"

### Discovery

"Who is the mysterious Coder in the northern region?"

### Creation

"What can I build today?"

### Scarcity

"I only have one request."

### Social status

"People know me because I discovered this mechanic."

### Persistent history

"My actions permanently changed this world."

### Community

"My group is building something."

---

# 31. Viral Potential

The game naturally creates shareable stories.

Examples:

> "Our NPC became angry at our group and created a rival faction."

> "We found an NPC who can manipulate gravity."

> "Someone used a 73-character request to create an exploit that changed the entire economy."

> "This NPC has been friends with 200 players but refuses to talk to one specific player."

> "A group of players accidentally caused a flood."

These stories can become:

- Short-form videos.
- Screenshots.
- Community posts.
- Streams.
- Reddit discussions.
- YouTube videos.

The world itself generates content.

---

# 32. Creator/Streamer Potential

Streamers could build relationships with NPCs publicly.

A streamer might say:

> "I'm going to convince Mira to help us."

Thousands of viewers watch the interaction.

The outcome isn't guaranteed.

Maybe Mira refuses.

Maybe she agrees.

Maybe she asks for a favor.

This creates unpredictable entertainment.

Different creators could develop different relationships with the same NPC.

---

# 33. Community Meta-Game

Eventually communities may maintain knowledge bases:

```text
MIRA
Specialization: Biology

Likes:
- Humility
- Exploration
- Helping villages

Dislikes:
- Violence
- Greed

Known capabilities:
- Plant growth
- Biological properties
- Organism spawning

Known relationships:
- Friendly with Group A
- Rivalry with Kael
```

Players become researchers of the world.

Information itself becomes valuable.

---

# 34. Example Player Journey

### Day 1

Player enters the world.

They meet ordinary NPCs.

They learn how to communicate.

### Day 2

They hear a rumor about a strange NPC who can change plants.

### Day 4

They find Mira.

Mira doesn't trust them.

### Day 7

The player helps Mira with a problem.

Mira becomes friendlier.

### Day 10

Mira agrees to accept their first request.

Player gets one <100-character request.

They carefully think about it.

### Day 20

The player has learned more about Mira's API capabilities.

They discover unusual combinations.

### Day 40

They form a group with other players.

They find other Coder NPCs.

### Day 100

The group has created something that did not previously exist in the world.

Other players begin using it.

### Day 300

The player's actions are now part of world history.

This is the intended progression.

---

# 35. Example Emergent Story

Suppose a player asks a Biology Coder:

> "Make these flowers grow when people sing."

The NPC implements it.

Players discover that voice causes flowers to grow.

A group begins harvesting the flowers.

Another Coder can manipulate their properties.

Someone discovers the flowers can be turned into fuel.

A new industry emerges.

A city begins using flower energy.

A faction tries to control the flowers.

Another group protests.

NPCs form opinions about the conflict.

The original player becomes historically important because they created the initial mechanic.

The developers never explicitly wrote:

> "Create the flower-energy economy."

The system emerged from player actions.

---

# 36. Game Engine

The initial implementation should use **Godot** for the 2D game client/runtime.

Godot is suitable because:

- It is open source.
- It has strong 2D support.
- It has a flexible node/scene system.
- It supports scripting.
- It can be extended.
- It is suitable for rapid prototyping.

However, the persistent multiplayer world should be server-authoritative.

The client should primarily handle:

- Rendering.
- Input.
- Local presentation.
- Audio.
- UI.

The server should own:

- World state.
- Player state.
- NPC state.
- Authentication.
- Relationships.
- Persistent objects.
- Coder API execution.
- Validation.
- World history.

---

# 37. Prototype Scope

The first prototype should be deliberately small.

### World

- One 2D map.
- Simple terrain.
- Simple objects.
- Basic player movement.

### Multiplayer

- Multiple connected players.
- Text chat.
- Basic voice communication.
- Groups.

### NPCs

- 10–20 AI NPCs.
- Persistent personalities.
- Basic memory.
- Relationships.
- NPC-to-player conversations.
- NPC-to-NPC conversations.

### Coder NPCs

Start with approximately 2–3.

Example:

- Architecture Coder.
- Biology Coder.
- Environment Coder.

Each gets a small API.

### Daily request

- One request per player per day.
- <100 characters.
- Request goes through a Coder NPC.
- NPC can accept/reject/modify it.
- API validator executes the final operation.

This is enough to validate the fundamental idea.

---

# 38. MVP Success Criteria

The first prototype should answer five questions.

### 1. Do NPCs feel alive?

Can players genuinely feel:

> "This NPC has a personality."

### 2. Do relationships feel meaningful?

Does gaining an NPC's trust actually matter?

### 3. Is the 100-character constraint fun?

Do players enjoy thinking about what to request?

### 4. Does world modification create emergent gameplay?

Can simple API capabilities produce unexpected outcomes?

### 5. Do players return because they are curious?

Do players think:

> "I wonder what happened while I was gone."

If the answer to these five questions is yes, the concept has a strong foundation.

---

# 39. Important Design Principle

The game should avoid becoming:

> **"ChatGPT inside a game."**

That would be too shallow.

Instead, the target is:

> **"A game world inhabited by autonomous artificial characters."**

The distinction is critical.

LLMs provide:

- Language.
- Reasoning.
- Planning.
- Interpretation.
- Personality expression.

The game provides:

- Rules.
- Physics.
- Persistence.
- Resources.
- Relationships.
- Consequences.
- Scarcity.
- Multiplayer interaction.

The combination creates the actual experience.

---

# 40. Long-Term Vision

If the initial system succeeds, the game could eventually expand from a small 2D sandbox into a large persistent artificial society.

Potential future systems:

- More Coder specializations.
- More sophisticated world APIs.
- Player-created organizations.
- NPC governments.
- Economies.
- Politics.
- Crime.
- Religion/culture as emergent systems.
- Large-scale construction.
- NPC-created technologies.
- Player-created civilizations.
- Cross-world travel.
- User-created worlds.
- Multiple persistent servers/worlds.
- Advanced programming interfaces.
- Player-authored rules.
- AI-generated quests.
- NPC-created businesses.
- NPC-controlled factions.

The ultimate goal is not to build every possible game mechanic ourselves.

It is to build a **simulation framework in which players and AI inhabitants can create new gameplay themselves.**

---

# 41. Product Philosophy

Three principles should guide development.

## 1. Agency

NPCs should have genuine reasons to act.

They should not exist only to respond to players.

## 2. Consequence

Player actions should have persistent effects.

If someone changes the world, the world should remember.

## 3. Scarcity

Power should be limited.

The small number of Coder NPCs and the one-request-per-day constraint are what make world modification meaningful.

---

# 42. The Core Gameplay Loop

The simplest representation of the game is:

```text
Explore
   ↓
Meet NPCs
   ↓
Talk
   ↓
Build relationships
   ↓
Discover capabilities
   ↓
Find Coder NPCs
   ↓
Earn their trust
   ↓
Think of a powerful <100-character request
   ↓
Modify the world
   ↓
Observe consequences
   ↓
Share / collaborate
   ↓
World evolves
   ↓
Return later
```

But underneath this loop is another:

```text
Humans
   ↕
AI NPCs
   ↕
World
   ↕
Coder NPCs
   ↕
World APIs
   ↕
Emergent systems
```

That interaction is the heart of the game.

---

# 43. One-Sentence Description

> **A persistent online 2D world where humans and autonomous AI characters live together, form relationships, and where a rare group of AI Coder NPCs can alter reality through limited programming abilities.**

---

# 44. The Ultimate Vision

The most ambitious version of this game should make a player say:

> "I don't know what is going to happen today."

Not because the developers scripted a surprise.

But because **thousands of humans and hundreds of autonomous AI characters are continuously interacting inside a persistent world.**

A player might log in and:

- Meet an NPC who remembers them.
- Hear that two NPCs are fighting.
- Discover that another player created something new.
- Find a Coder NPC.
- Convince that NPC to help them.
- Use their one daily request.
- Accidentally create an unexpected behavior.
- Watch other players exploit it.
- See NPCs react.
- Start a group around it.
- Log out.

And the world continues.

The next day, they return to find that the world has changed.

**That persistent uncertainty is the product.**
