// Prints an HTML file as PDF with the installed Chromium: node print.js in.html out.pdf
const { chromium } = require('playwright')
;(async () => {
  const [input, output] = process.argv.slice(2)
  const browser = await chromium.launch()
  const page = await browser.newPage()
  await page.goto('file://' + input, { waitUntil: 'networkidle' })
  await page.pdf({ path: output, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true })
  await browser.close()
})()
