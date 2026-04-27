Feature: Example login test

  Scenario: Successful login
    Given I am on the login page
    And I accept the cookie message
    When I click on <Login>
    And I login as "User1"
    Then I should see the dashboard
