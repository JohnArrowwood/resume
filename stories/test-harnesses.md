# Test Harnesses

These are the source notes for the test harnesses story, gathered in conversation with John. The finished story gets written from them later. For now they hold the facts, and the wording comes later.

## What a harness is

- A harness is the logic around the test. It's what supports and enables the tests.
- It's the library that tests are expressed in. John calls it a framework. The field calls it a harness.
- John has worked at 14 companies, from Intel in 1996 to FINRA in 2019. He built a harness at most of them.

## Example: the FIP login DSL at FINRA

- On the FIP team, John built a test DSL that describes the login flow in terms that read almost like English:

  ```javascript
  Doorbell
    .initiateLogin( url )
    .onLoginScreen()
      .enterUsername( user.username )
      .enterPassword( user.password )
      .submit()
    .onSecurityQuestionScreen()
      .answerSecurityQuestion( user.securityQuestions )
      .submit()
    .verifyLoginSuccessful()
  ```
