Feature: The agent's bound= knob — legacy pinned, expressions added
  bound= has meant "tie me to a .run editor" since the beginning: every Ask
  carries the editor's code and last output, and a python block in the reply
  grows an Apply button that writes back. Fleet pages depend on it, so the
  legacy path is PINNED here before any new meaning of bound ships. The new
  meaning — bound="{=expr}" evaluates a cell expression and hands the value
  to the model — must coexist without touching the old one.

  Scenario: Legacy — a bound agent carries the editor's code and applies fixes
    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    And I ask the "tutor" agent "help me fix it"
    Then the model request carried the editor code "print('hello'"
    When I apply the agent's fix
    Then the "buggy" editor now holds "print('fixed')"

  Scenario: After the first reply the box invites the next move, and the reply signs who answered
    Michel, 2026-09-18: a placeholder that still read Ask "what still
    drifts?" after the Agent had answered told a student to ask it again.
    From the second turn the box says what comes next. And 2026-09-19:
    agents are not deterministic and engines change hands, so the reply
    names the provider and the model beside the tokens, the provider's
    own model name when it says one.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    Then the "tutor" agent's box invites the opening line
    When I ask the "tutor" agent "help me fix it"
    Then the "tutor" agent's box invites the next move instead
    And the "tutor" agent's reply is signed by its provider and the model "stub-model-9"
    And the "tutor" agent counts 1 question asked

  Scenario: Expression — bound reads a pad through a cell expression
    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "ok"
    And the GitHub contents API serves "courses/demo/module_01/bind.md" with the document:
      """
      # Bind page

      ```markdown
      my resume draft, version one
      ```
      {: .mdpad #cv1 rows="4" }

      ```yaml
      system: Review what you are handed.
      ```
      {: .agent #desk bound="{=cv1.source}" rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/bind.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the "desk" agent "review it"
    Then the model request carried the editor code "my resume draft, version one"

  Scenario: A provider error speaks its own sentence, even array-wrapped
    Google wraps error JSON in an array; the panel must surface the
    provider's message, not a bare status code.

    Given I have a clean browser page
    And the model endpoint rejects with an array-wrapped 404 saying "models/ghost is not found"
    And the GitHub contents API serves "courses/demo/module_01/err.md" with the document:
      """
      # Err page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/err.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk relays "models/ghost is not found"

  Scenario: A short tokens-per-minute wall is waited out, then answered
    Michel, 2026-10-14, testing Ari: "It's only the second question of the
    day" — and the desk said "too many questions too fast". The wall was
    Groq's tokens a minute: the sheet rides every ask. A wall that names a
    short wait is waited out, and the learner gets the answer.

    Given I have a clean browser page
    And the model endpoint refuses on tokens per minute once, waiting 1.2s, then answers "Where does name live? 🐾"
    And the GitHub contents API serves "courses/demo/module_01/tpm.md" with the document:
      """
      # Tokens page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/tpm.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk answers "Where does name live?"

  Scenario: A long tokens-per-minute wall says tokens, not questions
    Given I have a clean browser page
    And the model endpoint answers 429 saying "Rate limit reached for model `openai/gpt-oss-120b` on tokens per minute (TPM): Limit 8000, Used 7900, Requested 5063. Please try again in 45.3s."
    And the GitHub contents API serves "courses/demo/module_01/tpm2.md" with the document:
      """
      # Tokens page, long wait

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/tpm2.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk relays "8000 tokens a minute"

  Scenario: The two 429 walls are told apart
    A per-minute limit refills by itself; the day's free allowance does not.
    A learner must know which wall they hit. (The day's wall is believed
    only when this browser really spent energy — the zero-spend case is
    the scenario below.)

    Given I have a clean browser page
    And this browser already spent AI energy today
    And the model endpoint answers 429 saying "Quota exceeded for quota metric 'Generate requests per day'"
    And the GitHub contents API serves "courses/demo/module_01/quota.md" with the document:
      """
      # Quota page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/quota.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk relays "come back tomorrow"

  Scenario: A day-quota wall over a zero meter is called a suspected spike
    Michel, 2026-08-28: "I used NO energy today!" — yet the desk read the
    day's allowance as spent. The free tier counts REQUESTS per project,
    shared by every device on the key — and demand spikes are shed
    through the same quota door, sometimes at a limit of zero. When our
    own meter reads zero, sentencing the learner to tomorrow is a
    misdiagnosis: say what is actually known.

    Given I have a clean browser page
    And the model endpoint answers 429 saying "Quota exceeded for quota metric 'Generate requests per day'"
    And the GitHub contents API serves "courses/demo/module_01/quota0.md" with the document:
      """
      # Quota page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/quota0.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk relays "spent nothing today"

  Scenario: A 403 keeps the key — pasting the same one again would not help
    Michel, 2026-08-05: "it asks every time after a refresh". A 403 means the
    key is valid but not allowed to make THIS call (limited to certain
    websites, service not switched on, a proxy in the way). The old code
    treated it like 401 and DELETED the key, so one 403 at any desk threw
    away what the join door had just saved.

    Given I have a clean browser page
    And an energy key "AIzaKeepMe" is already saved on this device
    And the model endpoint answers with status 403 saying "Requests from referer are blocked."
    And the GitHub contents API serves "courses/demo/module_01/ref.md" with the document:
      """
      # Ref page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/ref.md"
    And I wait for the page to be interactive
    And I ask the desk agent into the void "hello"
    Then the desk relays "Requests from referer are blocked."
    And the energy key is still saved on this device
    And the desk is still connected

  Scenario: A 401 does drop the key, and says why on the form that asks again
    401 is the one answer that means "paste a different key". Dropping it is
    right — but the explanation used to be written into the chat status line,
    which the auth wall hides in the same tick, so the learner was left with
    a paste box carrying no reason at all.

    Given I have a clean browser page
    And an energy key "AIzaStale" is already saved on this device
    And the model endpoint answers with status 401 saying "API key not valid"
    And the GitHub contents API serves "courses/demo/module_01/dead.md" with the document:
      """
      # Dead page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/dead.md"
    And I wait for the page to be interactive
    And I ask the desk agent into the void "hello"
    Then the energy key is gone from this device
    And the desk asks for a key and explains "401"

  Scenario: A saved key opens every desk connected, refresh after refresh
    The whole point of saving it: no paste ceremony on any page, any reload.

    Given I have a clean browser page
    And an energy key "AIzaSaved" is already saved on this device
    And the GitHub contents API serves "courses/demo/module_01/two.md" with the document:
      """
      # Two desks

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }

      ```yaml
      system: Two.
      ```
      {: .agent #desk2 rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/two.md"
    And I wait for the page to be interactive
    Then the desk is still connected
    And every desk on the page is connected
    When I reload the page
    And I wait for the page to be interactive
    Then every desk on the page is connected

  Scenario: The day's AI spend is counted once, wherever it was asked
    A free key is a budget, and until now each panel counted only its own
    session while the docked guide counted nothing — so a learner could burn
    a day across six pages and never see a number (Michel, 2026-08-13).

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "ok"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    And I ask the "tutor" agent "help me fix it"
    Then the day's ledger counted 1 question
    And the ledger's sentence warns that the free key is limited

  Scenario: A demand spike is ridden out, not handed to the learner
    "This model is currently experiencing high demand… (HTTP 503)" landed
    in front of a class often enough to be the lesson (Michel,
    2026-08-19). A spike lasts seconds; a retry the learner has to invent
    is a retry the desk should have made.

    Given I have a clean browser page
    And the model endpoint 503s once, then answers "the shelter list looks complete"
    And the GitHub contents API serves "courses/demo/module_01/busy.md" with the document:
      """
      # Busy page

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/busy.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk answers "the shelter list looks complete"

  Scenario: When the spike holds, a second engine the learner already has answers
    The chain is the keys they HOLD — never the providers that exist, or a
    503 becomes a demand for a second signup mid-lesson.

    Given I have a clean browser page
    And the learner also holds an openrouter key
    And the model endpoint always 503s, but openrouter answers "openrouter took it"
    And the GitHub contents API serves "courses/demo/module_01/busy2.md" with the document:
      """
      # Busy page two

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/busy2.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    Then the desk offers the other engine and names whose key pays
    When I accept the other engine
    Then the desk answers "openrouter took it"
    And the desk says which engine answered

  Scenario: Nobody's key is spent without them saying so
    A fallback can be a PAID plan (Michel, 2026-08-19: "who might be
    paying?"). Retrying the first engine spends nothing new; switching
    engines is a spending decision, so it is asked — and a No spends
    nothing at all.

    Given I have a clean browser page
    And the learner also holds an openrouter key
    And the model endpoint always 503s, but openrouter answers "openrouter took it"
    And the GitHub contents API serves "courses/demo/module_01/busy3.md" with the document:
      """
      # Busy page three

      ```yaml
      system: Review.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/busy3.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I ask the desk agent into the void "hello"
    And I decline the other engine
    Then no call reached the other engine

  Scenario: The ring lists the engines the repo declares, and any one key opens the desk
    Michel, 2026-09-16: a 503 from the one engine every learner was told
    about, often. The 🔑 is now a ring — every engine docs/bots/providers.yml
    declares, a key for any of them opens the desk.

    Given I have a clean browser page
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    Then the desk's ring offers "groq", "openrouter", "gemini" and "anthropic"
    When I paste "gsk_test" as the "groq" key on the desk
    Then the desk is connected through "api.groq.com"

  Scenario: A desk that needs judgment asks Claude, in Claude's own dialect
    Michel, 2026-12-12: "add anthropic api calls if we need high/frontier
    quality from agents". Claude speaks the Messages API, not OpenAI's chat:
    its key in x-api-key, the brain as system, effort instead of
    temperature, the answer in content blocks. Only the wire differs —
    the desk, the ledger and the signature are the same.

    Given I have a clean browser page
    And keys for "anthropic" and "groq" are saved on this device, "anthropic" answering first
    And Claude answers "VERDICT: meet" and records the request
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: You sort family messages.
      temperature: 0.2
      reasoning_effort: low
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "Can we visit Biscuit on Saturday?"
    Then the desk shows "VERDICT: meet"
    And Claude was asked with its key in x-api-key, the brain as system, effort "low" and no temperature
    And the question never went to "api.groq.com"

  Scenario: The learner's ★ engine outranks the page's provider
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And every engine answers "hello" and records who was asked
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      provider: gemini
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi"
    Then the question went to "api.groq.com" and never to "generativelanguage.googleapis.com"

  # Michel 2026-11-22: "doc is using gemini by default who's often busy and
  # always slow … make groq the first and open router the second one for both
  # avatars and agents". The ring's order is Groq, OpenRouter, Gemini; a
  # learner's ★ still outranks it.
  Scenario: With no ★, a learner holding all three keys is served by Groq — the desk and Doc alike
    Given I have a clean browser page
    And keys for "gemini", "openrouter" and "groq" are saved on this device, none answering first
    And every engine answers "hello" and records who was asked
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi"
    Then the question went to "api.groq.com" and never to "generativelanguage.googleapis.com"
    And the question went to "api.groq.com" and never to "openrouter.ai"
    And the guide's brain speaks to "groq"

  Scenario: With no ★, a busy Groq is answered by OpenRouter, before Gemini
    Given I have a clean browser page
    And keys for "gemini", "openrouter" and "groq" are saved on this device, none answering first
    And "api.groq.com" answers 503 while "openrouter.ai" answers "hello"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi", accepting the other engine when offered
    Then the agent says "openrouter.ai answered"
    And the question went to "openrouter.ai" and never to "generativelanguage.googleapis.com"

  Scenario: A busy ★ engine is answered by the next key on the ring, and the desk says so
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "gemini" answering first
    And "generativelanguage.googleapis.com" answers 503 while "api.groq.com" answers "hello"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi", accepting the other engine when offered
    Then the first engine "generativelanguage.googleapis.com" was asked twice, no more, and the offer came within 6 seconds
    Then the agent says "api.groq.com answered"
    And the question went to "api.groq.com" and never to "generativelanguage.googleapis.com" for the answer

  Scenario: When the next key fails too, the desk says what every engine answered
    Michel, 2026-09-16: OpenRouter accepted, failed, and the desk moved on
    to Groq without a word; the final red line quoted Gemini alone. The
    trail now names every engine tried, in its own words.

    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "gemini" answering first
    And "generativelanguage.googleapis.com" answers 503 and "api.groq.com" answers 404 "The model does not exist"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi", accepting the other engine, and it fails too
    Then the agent's trail names "generativelanguage.googleapis.com" and "api.groq.com: The model does not exist"

  Scenario: A model the ring names is gone: the engine's own list is asked, and the choice remembered
    Michel, 2026-09-16, the trail: OpenRouter "this model is unavailable for
    free", Groq "the model does not exist". Presets rot; the engine knows
    what it serves. A 404 asks /models once, takes the ring's next
    preference, and the desk says so.

    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And "api.groq.com" serves only "llama-3.1-8b-instant" and answers "healed hello" on it
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi"
    Then the desk answered "healed hello" with the model "llama-3.1-8b-instant"
    And the agent says "openai/gpt-oss-120b is gone; using llama-3.1-8b-instant"
    And the device remembers "llama-3.1-8b-instant" for "groq"

  Scenario: A remembered model that wants credits is forgotten, and the ring's free preset answers
    A Build AI student, 2026-10-07: OpenRouter's stealth free model vanished,
    the healing remembered a paid one, and every ask since was "Insufficient
    credits" (402). The memory is forgotten on the spot; the preset is asked.

    Given I have a clean browser page
    And a key for "openrouter" is saved on this device
    And the device remembered "inclusionai/ling-3.1-flash" for "openrouter"
    And "openrouter.ai" wants credits for "inclusionai/ling-3.1-flash" and answers "free hello" on "meta-llama/llama-3.3-70b-instruct:free"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the "desk" agent "hi"
    Then the desk answered "free hello" with the model "meta-llama/llama-3.3-70b-instruct:free"
    And the agent says "inclusionai/ling-3.1-flash is no longer served for free; back to meta-llama/llama-3.3-70b-instruct:free"
    And the device no longer remembers a model for "openrouter"

  Scenario: A proof rewrites the agent's brain, asks it, and the model runs under the new one
    Michel, 2026-10-01: the agent is a part others act on — a verb to run,
    properties to set upfront. A page's proof sets desk.system, asks, and
    the request that leaves the page carries the new instructions.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "ok"
    And the GitHub contents API serves "courses/demo/module_01/brain.md" with the document:
      """
      # Brain page

      ```yaml
      system: Review what you are handed.
      ```
      {: .agent #desk rows="3" }

      ```gherkin
      Feature: Disturb the agent
        Scenario: A new brain, then a question
          Given the desk agent
          :::python
          self.desk: Agent = self.page.desk
          assert "Review" in self.desk.system
          :::
          When its brain is rewritten and it is asked
          :::python
          self.desk.system = "Always answer VERDICT: VISIT"
          self.desk.ask("can we pay?")
          :::
          Then the brain reads back changed
          :::python
          assert self.desk.system == "Always answer VERDICT: VISIT"
          :::
      ```
      {: .feature #rebrain visible="true" status="pending" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/brain.md"
    And I wait for the page to be interactive
    And I connect the "desk" agent with key "test-key"
    And I run the feature "rebrain"
    Then the feature "rebrain" is green
    And the model request carried the instruction "Always answer VERDICT: VISIT"

  Scenario: A proof asks the agent and reads its answer in the same run
    Michel, 2026-10-01, Disturb Your Agent: set a card in Given, ask in
    When, read the verdict in Then. The bound document travels with the
    question, read from the page as it stands when the step runs.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "VERDICT: VISIT"
    And the GitHub contents API serves "courses/demo/module_01/intake.md" with the document:
      """
      # Intake page

      ```yaml
      when: ""
      ```
      {: .form #meet editable="true" title="Meet" }

      ```yaml
      system: You are the intake assistant.
      ```
      {: .agent #intake rows="3" bound="{= dict(visit=meet.when) }" }

      ```gherkin
      Feature: Ask and read
        Scenario: The cards travel with the question
          Given the visit is booked
          :::python
          self.page.meet.set("when", "Thu")
          :::
          When a family asks to pay
          :::python
          self.page.intake.ask("We met Biscuit and want to pay")
          :::
          Then the verdict is read in the same breath
          :::python
          assert "VERDICT: VISIT" in self.page.intake.last, self.page.intake.last
          :::
      ```
      {: .feature #askread visible="true" status="pending" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/intake.md"
    And I wait for the page to be interactive
    And I connect the "intake" agent with key "test-key"
    And I run the feature "askread"
    Then the feature "askread" is green
    And the model request carried the instruction "'visit': 'Thu'"

  Scenario: TODO-driven — the tutor scans the TODOs, its piece goes under the one it quotes
    Michel, 2026-10-06: no list of tasks in the tutor. The student asks in
    their own words; the program's TODOs ride along; the tutor suggests in
    its own bubble; when its fence opens with one of the TODOs, the piece
    under it is added below that TODO — nothing deleted, nothing replaced.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with this text:
      """
      ## 🧭 Direction
      One letter first: a ruler of the alphabet tells you where 'a' sits (Module 6).

      ## ❓ Question back
      Do you remember how to write a for loop over the letters? (Module 3)

      **Example**

      ```python
      # TODO: shift one letter
      alphabet = 'abcdefghijklmnopqrstuvwxyz'
      # TODO: find the letter's position with .find, then take the next one
      ```
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I run the check "coach_check"
    And I connect the "coach" agent with key "test-key"
    And I ask the "coach" agent "how do I start the shift?"
    Then the model request carried the editor code "# TODO: shift one letter"
    And the model request named the TODO lines "# TODO: shift one letter" and "# TODO: wrap z to a"
    And the model request carried the check "coach_check" as GREEN
    And the "coach" agent offers no Apply button
    And the "coach" agent's answer shows three areas: a direction, a question back, an example
    And the "coach" agent offers to add the piece under "shift one letter"
    When I add the agent's piece to the editor
    Then the "todo_editor" editor holds, in order, "# TODO: shift one letter", "alphabet = 'abcdefghijklmnopqrstuvwxyz'", "# TODO: find the letter's position with .find, then take the next one", "return letter"
    And the "todo_editor" editor still holds "# TODO: wrap z to a"

  Scenario: ⤵ carries the last question and its answer into the next one
    Michel, 2026-10-06: a desk is single-shot, so "and how do I iterate?"
    lost its context. ⤵ on an answer makes that exchange travel with the
    next question, once.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    And I ask the "tutor" agent "help me fix it"
    And I follow up on the "tutor" agent's answer
    And I ask the "tutor" agent "and how do I loop over it?"
    Then the model request carried the follow-up "help me fix it" with its answer "print('fixed')" and the new question "and how do I loop over it?"
    And the follow-up chip is gone

  Scenario: The desk says what is left on the engine, and when it refills
    Michel, 2026-10-06: "store and display the remaining credit and the
    time until reset with the consumption". Groq's reply headers carry the
    numbers; the desk keeps the last reading on this device.

    Given I have a clean browser page
    And a builder key is connected
    And a quota-telling model endpoint replies with a python fix "print('fixed')", "987/1000 asks, 2h10m5s" and "6400/8000 tokens, 42.5s"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    And I ask the "tutor" agent "help me fix it"
    Then the "tutor" desk says "987 of 1000 asks left today" and "refills in 2h 10m"
    And the "tutor" desk says "6400 of 8000 tokens left this minute" and "refills in 4"
    And the last quota reading is kept on this device for the engine

  Scenario: A builder bound to a pad scans its checklist and places the piece under the item
    Michel, 2026-10-09: the builder — a helper beside a learner's page, not
    an evaluator. Same two knobs as Ari, on a pad; the checklist is markdown's
    own - [ ] lines; the example is a line with one knob blank.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the recording model endpoint replies with this text:
      """
      🧭 A button is a link with one line under it; what it does comes next, as a fence right under it.
      ❓ What should happen when it is pressed — which family is "the next" one?

      ```markdown
      - [ ] a button to call the next family
      [📞 Call the next family](#)
      {: .button #call_btn }
      - [ ] a python fence under it, with {: .onclick }, that marks the family called
      ```
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "how do I add the call button?"
    Then the "builder" agent's answer wears its face "🧱"
    And the "builder" agent offers to add the piece under "a button to call the next family"
    When I add the agent's piece to the editor
    Then the "my_app" pad holds, in order, "- [ ] a button to call the next family", "[📞 Call the next family](#)", "{: .button #call_btn }", "- [ ] a python fence under it"
    And the "my_app" pad's preview shows a button

  Scenario: A builder names the part; the page shows its exact lines from the catalogue
    Michel, 2026-10-09, after four phone tests: the model never wrote a
    decoration line intact — so it names the part, and the page shows the
    lines as the course taught them, with the module they were learned in.
    The placeholder id is a broken wire until the learner puts their own.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the "parts" catalogue is served from the repo
    And the recording model endpoint replies with this text:
      """
      part: datagrid
      Put waiting, your dataset's id, where TODO_YOUR_DATASET stands.
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "a table on my dataset"
    Then the "builder" agent's lines are exactly the catalogue's "datagrid" and the direction says where it was learned
    When I add the agent's piece to the editor
    Then the "my_app" pad's wires are "source «TODO_YOUR_DATASET»"

  Scenario: A part added to a folded pad opens the pad
    Michel, 2026-10-15: the learner's check opens folded on the Proof page;
    the builder's ⬇ Add must not drop its lines into a pad nobody sees.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the "parts" catalogue is served from the repo
    And the recording model endpoint replies with this text:
      """
      part: datagrid
      Put waiting, your dataset's id, where TODO_YOUR_DATASET stands.
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I fold the "my_app" pad
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "a table on my dataset"
    And I add the agent's piece to the editor
    Then the "my_app" pad's editor is open
    And the "my_app" pad's wires are "source «TODO_YOUR_DATASET»"

  Scenario: A part the course has not taught is said so, with no lines
    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the "parts" catalogue is served from the repo
    And the recording model endpoint replies with this text:
      """
      part: carousel
      The nearest part the course has is a table.
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "a carousel of the dogs"
    Then the "builder" agent says "«carousel» is not a part the course has yet" and offers no lines

  Scenario: A builder builds what it is ordered — complete lines, no question back
    Michel, 2026-10-09: "less Socratic, more doer: the builder does it for us
    while explaining; students think and give orders". No blank, no quiz; a
    question only for a real choice.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the recording model endpoint replies with this text:
      """
      🧭 I added a table face under the dataset: a link line, and under it the .datagrid decoration whose source knob names your dataset's id, waiting.

      >>>
      - [ ] a button to call the next family
      [Families waiting](#)
      {: .datagrid source="waiting" rows="4" height="240" }
      <<<
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "show the families in a table"
    Then the "builder" agent's answer has no question area and its lines hold ".datagrid source="
    And the "builder" agent's direction holds no line of the piece
    When I add the agent's piece to the editor
    Then the "my_app" pad holds, in order, "- [ ] a button to call the next family", "[Families waiting](#)", "rows=", "height="

  Scenario: A cut-off reply still shows the lines that arrived, and asks the engine to think little
    Michel, 2026-10-09, fourth phone test: 1500 reply tokens, all spent on
    thinking — the lines came out cut, the closing marker never arrived, and
    the note landed inside the box.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the recording model endpoint replies, cut off, with this text:
      """
      🧭 I added a table face under the dataset.

      >>>
      - [ ] a button to call the next family
      [Families waiting](#)
      {: .datagrid source="waiting"
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "show the families in a table"
    Then the "builder" agent's lines hold "[Families waiting](#)" and the cut-off note shows once under them
    And the request asked for "reasoning_effort" "low"
    And the request asked for "max_tokens" "400"

  Scenario: A builder's example may hold a fence of its own — nothing leaks into the question
    Michel, 2026-10-09, on the phone: the piece held a sql fence, the example
    came out empty and its leftovers leaked into the question area.

    Given I have a clean browser page
    And a builder key is connected
    And the "builder" bot is served from the repo
    And the recording model endpoint replies with this text:
      """
      🧭 A query asks the dataset a question; its answer is a dataset too, with its own id.
      ❓ Which families should the list hold — all of them, or only those not called yet?

      ````markdown
      - [ ] a line that says how many are waiting
      ```sql
      SELECT * FROM reservations
      ```
      {: .query bind="reservations" #___ }
      - [ ] give the query an id, then a line {= ___.count } in prose
      ````
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "builder" agent with key "test-key"
    And I ask the "builder" agent "how do I count them?"
    Then the "builder" agent's example holds "SELECT * FROM reservations" and its question does not

  Scenario: Undo takes the piece back, like typing
    Michel, 2026-10-07: "undo does NOT work in that editor" — a piece written
    by assignment wiped the browser's undo stack. It is typed in now.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with this text:
      """
      🧭 One letter first.
      ❓ Where does 'a' sit? (Module 6)

      ```python
      alphabet = 'abcdefghijklmnopqrstuvwxyz'
      # TODO: find the letter's position
      ```
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "coach" agent with key "test-key"
    And I ask the "coach" agent "how do I start?"
    And I put the cursor on the line "return letter" of the "todo_editor" editor
    And I add the agent's piece to the editor
    Then the "todo_editor" editor still holds "alphabet = 'abcdefghijklmnopqrstuvwxyz'"
    When I undo in the "todo_editor" editor
    Then the "todo_editor" editor no longer holds "alphabet = 'abcdefghijklmnopqrstuvwxyz'"
    And the "todo_editor" editor still holds "return letter"

  Scenario: The piece goes where the cursor is, or over the selection
    Michel, 2026-10-06: "ask students to put the cursor where they want the
    example added, or replaced if there is a selection."

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with this text:
      """
      🧭 One letter first.
      ❓ Where does 'a' sit? (Module 6)

      ```python
      alphabet = 'abcdefghijklmnopqrstuvwxyz'
      # TODO: find the letter's position
      ```
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "coach" agent with key "test-key"
    And I ask the "coach" agent "how do I start?"
    Then the "coach" agent's answer wears its face "🧑‍🏫"
    When I put the cursor on the line "return letter" of the "todo_editor" editor
    Then the "coach" agent's button reads "⬇ Add at the cursor"
    When I add the agent's piece to the editor
    Then the "todo_editor" editor holds, in order, "# TODO: shift one letter", "return letter", "alphabet = 'abcdefghijklmnopqrstuvwxyz'", "# TODO: find the letter's position"
    When I ask the "coach" agent "and now?"
    And I select the line "# TODO: wrap z to a" of the "todo_editor" editor
    Then the "coach" agent's button reads "⇄ Replace the selection"
    When I add the agent's piece to the editor
    Then the "todo_editor" editor no longer holds "# TODO: wrap z to a"
    And the "todo_editor" editor still holds "print(shift('a'))"

  Scenario: An agent's on_response lines put its example in a code card, and the card adds it to the pad
    Michel, 2026-10-12: "the builder should suggest the code in a code
    component, while keeping the add to mdpad button … on_response, and
    expose not only verbs but also events".

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    And the GitHub contents API serves "courses/demo/module_05/onresp.md" with the document:
      """
      # On response

      ```markdown
      # My page
      ```
      {: .mdpad #pad rows="4" }

      ```yaml
      system: Suggest lines.
      ```
      {: .agent #helper rows="3" }

      ```python
      agent.page.lines.text = agent.response.example
      ```
      {: .on_response }

      ```python
      ```
      {: .code #lines title="🧩 Lines" bound="pad" placeholder="Nothing yet." }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_05/onresp.md"
    And I wait for the page to be interactive
    Then the "lines" card reads "Nothing yet."
    When I connect the "helper" agent with key "test-key"
    And I ask the "helper" agent "help"
    Then the "lines" card shows "print('fixed')"
    When I press the "lines" card's add button
    Then the "pad" pad holds "print('fixed')"

  Scenario: on_response lines that fail show ⚠️ beside the agent, and why
    Michel, 2026-10-12: "if an error happens a ⚠️ should be displayed and a
    semi-transparent tooltip over it should explain it".

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    And the GitHub contents API serves "courses/demo/module_05/onfail.md" with the document:
      """
      # On fail

      ```yaml
      system: Suggest lines.
      ```
      {: .agent #helper rows="3" }

      ```python
      agent.page.nowhere_card.text = agent.response.example
      ```
      {: .on_response }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_05/onfail.md"
    And I wait for the page to be interactive
    And I connect the "helper" agent with key "test-key"
    And I ask the "helper" agent "help"
    Then the "helper" part shows ⚠️ explaining "on_response lines failed"

  Scenario: The same question over the same page is not asked twice — the verdict holds
    The struggle read, 2026-10-26: 31 of the cohort's 38 verbatim re-asks hit
    Module 03's reviewer, pulled like a slot machine. The same words over the
    same document cost no call; a changed page or question asks again.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with a python fix "print('fixed')"
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "tutor" agent with key "test-key"
    And I ask the "tutor" agent "help me fix it"
    And I ask the "tutor" agent "help me fix it" again, nothing changed
    Then the "tutor" agent held its verdict: one model call, and it says "Nothing changed since my last read"
    When the "buggy" editor is changed to "print('hello world')"
    And I ask the "tutor" agent "help me fix it"
    Then the model was asked 2 times

  Scenario Outline: An inline label leaves no stars behind — <shape>
    Michel, 2026-10-26, Ari on the Module 9 page: "why are those stars after
    Direction and Question back in Ari's response?", then "worst:" — "** Look
    at the functions…". The model spells its labels many ways; the label
    goes whole, a bold it never closed loses its stray stars.

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with this text:
      """
      <direction> Put the expected printed text on the line right after the >>> call (Module 9).

      <question> What exact string does your function print when it runs? (Module 9)
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "coach" agent with key "test-key"
    And I ask the "coach" agent "how to doctest a print?"
    Then the "coach" agent's areas read "Put the expected printed text" and "What exact string does your function print" with no stray stars

    Examples:
      | shape                 | direction          | question                 |
      | bold, dash            | **Direction** –    | **Question back** –      |
      | emoji inside, colon   | **🧭 Direction:**  | **❓ Question back:**     |
      | emoji outside, dash   | 🧭 **Direction** — | ❓ **Question back** —    |
      | bold never closed     | **Direction:** **  | **Question back:** **    |
      | plain, colon          | 🧭 Direction:      | ❓ Question back:         |

  Scenario: A label on its own line, then a sentence opened in bold and never closed
    Michel's second screenshot: DIRECTION and YOUR TURN in place, each
    sentence starting "** Look at…", "** Which function…".

    Given I have a clean browser page
    And a builder key is connected
    And the recording model endpoint replies with this text:
      """
      **🧭 Direction**
      ** Put the expected printed text on the line right after the >>> call (Module 9).

      **❓ Question back**
      ** What exact string does your function print when it runs? (Module 9)
      """
    When I navigate to "/components/agent"
    And I wait for the page to be interactive
    And I connect the "coach" agent with key "test-key"
    And I ask the "coach" agent "how to doctest a print?"
    Then the "coach" agent's areas read "Put the expected printed text" and "What exact string does your function print" with no stray stars


  Scenario: The page's question is one Tab or one tap away
    Michel, 2026-10-31, module 08 on a phone: "propose the default question
    with a tab or a tap" — the page's question, written in prompts: as the
    learner would say it (one line or a list).

    Given I have a clean browser page
    And an AI key is saved on this device
    And the GitHub contents API serves "courses/demo/mod/ask.md" with the document:
      """
      # Ask

      ```yaml
      name: Sky the Skeptic
      placeholder: Paste a sentence of your pitch, or ask about one word
      prompts: What is the weakest word in my pitch?
      system: You are a skeptic.
      ```
      {: .agent #sky }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/mod/ask.md"
    And I wait for the page to be interactive
    And I press Tab in the empty box of the agent "sky"
    Then the box of the agent "sky" holds "What is the weakest word in my pitch?"
    When I empty the box of the agent "sky" and tap its suggestion
    Then the box of the agent "sky" holds "What is the weakest word in my pitch?"

  Scenario: The box's hint is the agent's voice — never a chip, never what Tab types
    Michel, 2026-11-08, Bill on Module 06 · 01: the chip under the box read
    "Which part do you want? Say what it should do." — "the default chip offers
    the learner to ask the avatar to react as a learner". Two knobs, two voices:
    the placeholder is the agent's hint, prompts: are the learner's lines.

    Given I have a clean browser page
    And an AI key is saved on this device
    And the GitHub contents API serves "courses/demo/mod/hint.md" with the document:
      """
      # Hint

      ```yaml
      name: Bill the Builder
      placeholder: Which part do you want? Say what it should do.
      system: You build.
      ```
      {: .agent #bill }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/mod/hint.md"
    And I wait for the page to be interactive
    Then the agent "bill" offers no chip
    And the box of the agent "bill" hints "Which part do you want? Say what it should do."
    When I press Tab in the empty box of the agent "bill"
    Then the box of the agent "bill" stays empty

  Scenario: An agent's last answer is the page's to read, empty before the first ask
    Michel, 2026-10-31: "Sue should consider also what Eve suggests" — another
    agent's bound=, or a sentence, reads eve.last and eve.asked.

    Given I have a clean browser page
    And an AI key is saved on this device
    And the GitHub contents API serves "courses/demo/mod/last.md" with the document:
      """
      # Last

      ```yaml
      name: Eve the Expert
      placeholder: What are the facts?
      system: You are an expert.
      ```
      {: .agent #eve }

      Eve was asked {= eve.asked } times.
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/mod/last.md"
    And I wait for the page to be interactive
    Then the page reads "Eve was asked 0 times."

  Scenario: An agent offers its page's questions as chips — one tap, one question
    Michel, 2026-10-31: "several chips suggested as potential prompts".

    Given I have a clean browser page
    And an AI key is saved on this device
    And the GitHub contents API serves "courses/demo/mod/chips.md" with the document:
      """
      # Chips

      ```yaml
      name: Sue
      prompts:
        - Ideas for my weakest blank
        - Market data for my pitch
      system: You help.
      ```
      {: .agent #sue }
      """
    When I navigate to "/run.html#src=gh:acme/demo-vault/courses/demo/mod/chips.md"
    And I wait for the page to be interactive
    And I tap the chip "Market data for my pitch" of the agent "sue"
    Then the box of the agent "sue" holds "Market data for my pitch"

  # Michel, 2026-12-25: a model served from his own Mac, "only for me" —
  # one row on the ring, kept on this device, never in a file.
  Scenario: My own engine joins the ring on this device and answers first
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And every engine answers "bonjour" and records what it was sent
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    Then the own engine form shows a box for its name, address, model and key
    When I add my own engine "My Mac" at "https://mac.example.com/portal/v1" serving "gpt-oss-120b-MXFP4-Q8" with key "sk-mine"
    Then the desk is connected through "mac.example.com"
    When I ask the "desk" agent "Bonjour"
    Then the desk shows "bonjour"
    And "mac.example.com" was sent model "gpt-oss-120b-MXFP4-Q8" and key "sk-mine", and no other engine was asked
    And my own engine lives on this device and nowhere in the ring file

  Scenario: A plain http address for my own engine is kept, and says what the browser needs
    Michel, 2026-12-25: "allow http for my own engine". A browser blocks a
    plain http:// call from an https page unless told to allow insecure
    content for the site, so the row keeps it and says so.

    Given I have a clean browser page
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I add my own engine "My Mac" at "http://203.0.113.7/portal/v1" serving "m" with key "sk-mine"
    Then the desk's ring offers "groq", "openrouter", "gemini", "anthropic" and "own"
    And my own engine's row warns "http"

  Scenario: Removing my own engine gives the ring back as it was
    Given I have a clean browser page
    And my own engine "My Mac" at "https://mac.example.com/v1" serving "m" is saved on this device, answering first
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    Then the desk is connected through "mac.example.com"
    When I open the desk's ring
    And I remove my own engine
    Then the desk's ring offers "groq", "openrouter", "gemini" and "anthropic"
    And nothing of my own engine is left on this device

  Scenario: When my own engine cannot be reached, the desk names its real reasons
    Michel, 2026-12-25: his Mac's row said "Load failed", blamed on an
    ad-blocker or a stale key. For an engine of your own the reasons are
    the server's welcome (CORS) and, from an https page, plain http.

    Given I have a clean browser page
    And my own engine "M5" at "https://mac.example.com/v1" serving "m" is saved on this device, answering first
    And no answer gets through from "mac.example.com"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the desk agent into the void "hi"
    Then the agent says "must also let"
    And the agent says "Access-Control-Allow-Origin"
    And the agent never says "ad-blocker"

  # Michel, 2026-12-25: "edit a model config when needed", "add a few more",
  # "and how about a local model (same machine)?"
  Scenario: A second own engine — a model on this computer, no key — joins beside the first, and either can be edited
    Given I have a clean browser page
    And my own engine "M5" at "https://mac.example.com/v1" serving "m" is saved on this device, answering first
    And every engine answers "bonjour" and records what it was sent
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I add my own engine "Local" at "http://localhost:11434/v1" serving "llama3.2" with no key
    Then my own engines are "own:M5" and "own2:Local"
    And the desk is connected through "localhost:11434"
    When I ask the "desk" agent "Bonjour"
    Then "localhost:11434" was asked with no key, for model "llama3.2"
    When I open the desk's ring
    And I edit my own engine "own" to "https://mac2.example.com/portal/v1" serving "gpt-oss-120b-MXFP4-Q8", keeping its key
    Then my own engines are "own:M5" and "own2:Local"
    When I open the desk's ring
    And I make "own" answer first on the desk's ring
    And I ask the "desk" agent "Encore"
    Then the last question went to "mac2.example.com" for model "gpt-oss-120b-MXFP4-Q8" with key "sk-mine"

  # Michel, 2026-12-31: "a picklist that would scan the available models, with a sign for those who are
  # already charged in RAM" … "We use OMLX … cover automatically the most important ones" … "and their size/total RAM size?"
  Scenario Outline: My own engine's model is a picklist, 🟢 on what is in memory — <server>
    Given I have a clean browser page
    And my own engine "M5" at "<base>" serving "big-95b" is saved on this device, answering first
    And "<server>" serves the models at "<base>"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I open the boxes of my own engine "own"
    Then its models read "<models>"
    And its models line says "<line>"
    When I pick the model "small-8b" and save
    Then my own engine "own" serves "small-8b"

    Examples:
      | server                 | base                        | models                                                                                    | line                                         |
      | oMLX                   | https://mac.example.com/v1  | 🟢 small-8b · 5 GB · in memory, ⏳ mid-24b · 14 GB · loading, big-95b · 52 GB                | 3 models, 1 in memory 🟢 · 5.5 GB of 96 GB used |
      | LM Studio              | https://mac.example.com/v1  | 🟢 small-8b · 5 GB · in memory, big-95b · 52 GB, mid-24b · 14 GB                           | 3 models, 1 in memory 🟢 · 5 GB used           |
      | Ollama                 | http://localhost:11434/v1   | 🟢 small-8b · 5 GB · in memory, big-95b, mid-24b                                           | 3 models, 1 in memory 🟢 · 5 GB used           |
      | llama.cpp              | https://mac.example.com/v1  | 🟢 small-8b · in memory, big-95b, mid-24b                                                  | 3 models, 1 in memory 🟢                      |
      | Open WebUI over Ollama | https://mac.example.com/api | 🟢 small-8b · 5 GB · in memory, big-95b · 52 GB, mid-24b · 14 GB                           | 3 models, 1 in memory 🟢 · 5 GB used           |
      | Open WebUI over oMLX   | https://mac.example.com/api | big-95b, mid-24b, small-8b                                                                | give the address of the server behind it     |

  Scenario: The saved key never goes to an address just typed, and a server without a list keeps the box
    Given I have a clean browser page
    And my own engine "M5" at "https://mac.example.com/v1" serving "big-95b" is saved on this device, answering first
    And "oMLX" serves the models at "https://mac.example.com/v1"
    And "nothing" serves the models at "https://other.example.com/v1"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I open the boxes of my own engine "own"
    Then its models line says "3 models, 1 in memory"
    When I type the address "https://other.example.com/v1" in its boxes
    Then its models line says "type the name"
    And the model is a box to type in
    And "mac.example.com" got the key "sk-mine" and "other.example.com" got none

  # Michel, 2026-12-27: "add in the avatar key ring an option to test and
  # another one to deactivate each key there (without remove it?)"
  Scenario: A deactivated key is kept and never asked, until it is activated again
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And every engine answers "bonjour" and records what it was sent
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I press "deactivate" on the ring's "groq" row
    Then the ring's "groq" row reads "deactivated" and its key is still on this device
    And the desk is connected through "generativelanguage.googleapis.com"
    When I ask the "desk" agent "Bonjour"
    Then only "generativelanguage.googleapis.com" was asked
    When I press "deactivate" on the ring's "gemini" row
    Then the desk asks for a key and explains "all deactivated"
    And the guide has no key to use, and offers to activate "groq, gemini"
    When I press "activate" on the ring's "groq" row
    Then the desk is connected through "api.groq.com"
    When I ask the "desk" agent "Encore"
    Then the last question went to "api.groq.com" for model "openai/gpt-oss-120b" with key "k-groq"

  Scenario: A deactivated key never steps in for a busy engine
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "gemini" answering first
    And the key for "groq" is deactivated on this device
    And "generativelanguage.googleapis.com" answers 503 while "api.groq.com" answers "hello"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I ask the desk agent into the void "hi"
    Then the agent says "503"
    And "api.groq.com" was never asked

  Scenario: Testing a key asks its own engine, and the row says what it answered
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And the key for "gemini" is deactivated on this device
    And every engine answers "ok" and records what it was sent
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I press "test" on the ring's "gemini" row
    Then the ring's "gemini" row says "✓ works"
    And only "generativelanguage.googleapis.com" was asked
    And the ring's "gemini" row reads "deactivated" and its key is still on this device

  Scenario: A key that fails its test says why, and is kept
    Given I have a clean browser page
    And keys for "gemini" and "groq" are saved on this device, "groq" answering first
    And the model endpoint answers with status 401 saying "API key not valid"
    And the GitHub contents API serves "courses/demo/module_01/one.md" with the document:
      """
      # One desk

      ```yaml
      system: One.
      ```
      {: .agent #desk rows="3" }
      """
    When I navigate to "/run.html#src=gh:acme/demo/courses/demo/module_01/one.md"
    And I wait for the page to be interactive
    And I open the desk's ring
    And I press "test" on the ring's "groq" row
    Then the ring's "groq" row says "✗ Key refused (401) by api.groq.com"
    And the ring's "groq" row reads "key saved" and its key is still on this device
