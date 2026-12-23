// Local Koishi v4 example. No subscriptions, background jobs or bot tokens here.
const { Schema, h } = require('koishi')
exports.name = 'pudding-express'
exports.Config = Schema.object({
  repository: Schema.string().required().description('OWNER/REPO with a public output branch'),
  animation: Schema.boolean().default(false).description('GIF for adapters that support it'),
  linkOnly: Schema.boolean().default(false).description('Respond with a link instead of media'),
})
exports.apply = (ctx, config) => {
  if (!/^[a-z0-9][a-z0-9-]{0,38}\/[a-z0-9_.-]{1,100}$/i.test(config.repository) || ['.','..'].includes(config.repository.split('/')[1])) throw new Error('Configure OWNER/REPO')
  const base = 'https://raw.githubusercontent.com/' + config.repository + '/output/pudding.'
  ctx.command('pudding', 'Show the latest Pudding Express calendar').alias('布丁猫').action(({session}) => {
    if (config.linkOnly) return base + 'gif'
    const gif = config.animation && session.platform !== 'qq'
    return h.image(base + (gif ? 'gif' : 'png'))
  })
}
