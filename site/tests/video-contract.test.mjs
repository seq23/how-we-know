import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const questions = JSON.parse(fs.readFileSync('content/questions.json', 'utf8'))
const queue = JSON.parse(fs.readFileSync('production/video-queue.json', 'utf8'))
test('all twenty queued videos map one-to-one to canonical articles', () => {
  assert.equal(queue.length, 20)
  for (const item of queue) {
    const question = questions.find((record) => record.slug === item.articleSlug)
    assert.ok(question, item.query)
    assert.equal(item.query, question.question)
    assert.equal(item.articlePath, `/questions/${question.slug}`)
  }
})

import { createHash } from 'node:crypto'
import { validatePublication } from '../scripts/video-publication-evidence.mjs'

const observed = JSON.parse(fs.readFileSync('production/video-availability.json', 'utf8')).observations
const publication = {
  questions, queue,
  ledger: JSON.parse(fs.readFileSync('../loop/state/ledger.json', 'utf8')).published,
  captions: JSON.parse(fs.readFileSync('../loop/state/captions.json', 'utf8')).videos,
  observations: observed,
  readCaption: (episode) => fs.readFileSync('../captions/' + episode + '.srt', 'utf8'),
}

test('public video IDs and transcripts have publication evidence, not retired links or draft text', () => {
  validatePublication(publication)
})

test('reintroducing either known unavailable player is rejected', () => {
  for (const observation of observed) {
    for (const videoId of observation.unavailableVideoIds) {
      const candidate = structuredClone(questions)
      const item = candidate.find((q) => q.slug === observation.articleSlug)
      item.video = { ...item.video, status: 'published', videoId }
      const candidateQueue = structuredClone(queue)
      candidateQueue.find((q) => q.articleSlug === observation.articleSlug).videoId = videoId
      assert.throws(() => validatePublication({ ...publication, questions: candidate, queue: candidateQueue }), /known unavailable video ID/u)
    }
  }
})

test('a verified caption is accepted, but private, draft or direction-filled recordings are rejected', () => {
  const slug = 'example'
  const id = 'example1234'
  const episode = '01-example'
  const spoken = 'This is the verified spoken answer.'
  const srt = (text) => '1\n00:00:00,000 --> 00:00:05,000\n' + text + '\n'
  const fixture = (caption, transcript = caption, privacy = 'public') => ({
    questions: [{ slug, video: { status: 'published', videoId: id, title: 'Example', descriptionFirstLine: 'Example answer.', thumbnailUrl: 'https://i.ytimg.com/vi/' + id + '/maxresdefault.jpg', uploadDate: '2026-12-29', duration: 'PT5S', transcript, chapters: [{ time: '0:00', title: 'Answer' }], publiclyVerifiedOn: '2026-12-29' } }],
    queue: [{ articleSlug: slug, videoId: id }],
    ledger: [{ slug: episode, video_id: id, privacy }],
    captions: { [id]: { slug: episode, verified_at: '2026-12-29', srt_sha256: createHash('sha256').update(srt(caption)).digest('hex') } },
    observations: observed,
    readCaption: () => srt(caption),
  })
  validatePublication(fixture(spoken))
  assert.throws(() => validatePublication(fixture(spoken, spoken, 'private')), /no unique affirmative public ledger record/u)
  assert.throws(() => validatePublication(fixture(spoken, 'draft script')), /transcript diverges/u)
  assert.throws(() => validatePublication(fixture('The video should visualize the bay.')), /production directions in recording/u)
})
