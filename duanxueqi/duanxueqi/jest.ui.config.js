module.exports = {
  testEnvironment: 'node',
  testMatch: ['<rootDir>/tests/ui/smoke.test.js'],
  setupFilesAfterEnv: ['<rootDir>/tests/ui/setup.js'],
  testTimeout: 120000,
  verbose: true
}
