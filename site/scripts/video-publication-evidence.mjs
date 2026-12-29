// Offline publication contract. A historical upload receipt is not sufficient
// to expose a player or a transcript. Match the channel ledger and verified
// captions, and withhold any ID known to be unavailable from a public check.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

const normalized = (text) => String(text ?? '').trim().replace(/\s+/gu, ' ')

export function transcriptFromSrt(srt) {
  const cues = srt.trim().split(/\r?\n\s*\r?\n/u)
  assert.ok(cues.length > 0 && cues[0].trim(), 'caption track is empty')
  return normalized(cues.map((cue) => {
    const [number, time, ...lines] = cue.split(/\r?\n/u)
    assert.match(number.trim(), /^\d+$/u, 'invalid caption cue index')
    assert.match(time ?? '', /^\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}$/u, 'invalid caption time range')
    assert.ok(lines.length, 'caption cue has no text')
    return lines.join(' ')
  }).join(' '))
}

const productionDirections = /\b(?:the video should visualize|before the closing,? compare|build the episode as|the visual should not imply)\b/iu

export function validatePublication({ questions, queue, ledger, captions, observations, readCaption }) {
  assert.ok(questions.length > 0, 'no question records to verify')
  assert.equal(queue.length, questions.length, 'question and video queues differ')
  assert.ok(observations.length > 0, 'no availability observations to verify')
  const blocked = new Set(observations.flatMap((row) => row.unavailableVideoIds))
  assert.ok(blocked.size > 0, 'availability observations have no unavailable video IDs')
  for (const [index, question] of questions.entries()) {
    const slug = question.slug
    const video = question.video
    const queued = queue.find((row) => row.articleSlug === slug)
    assert.ok(queued, slug + ': missing video queue record')
    for (const id of [video.videoId, queued.videoId]) assert.ok(!blocked.has(id), slug + ': known unavailable video ID')
    assert.equal(queued.videoId, video.videoId, slug + ': question and video queue IDs differ')
    if (video.status !== 'published') {
      assert.equal(video.videoId, null, slug + ': non-published video must not expose a player')
      if (video.status === 'unavailable') {
        for (const field of ['title', 'descriptionFirstLine', 'thumbnailUrl', 'uploadDate', 'duration', 'transcript']) {
          assert.equal(video[field], null, slug + ': unavailable recording carries public ' + field)
        }
        assert.deepEqual(video.chapters, [], slug + ': unavailable recording carries public chapters')
      }
      continue
    }
    assert.match(video.videoId ?? '', /^[A-Za-z0-9_-]{11}$/u, slug + ': invalid public video ID')
    for (const field of ['title', 'descriptionFirstLine', 'thumbnailUrl', 'uploadDate', 'duration', 'transcript']) {
      assert.ok(normalized(video[field]), slug + ': public recording lacks ' + field)
    }
    assert.ok(video.chapters?.length, slug + ': public recording lacks chapters')
    assert.match(video.publiclyVerifiedOn ?? '', /^\d{4}-\d{2}-\d{2}$/u, slug + ': public player verification date absent')
    const episode = String(index + 1).padStart(2, '0') + '-' + slug
    const rows = ledger.filter((row) => row.slug === episode && row.video_id === video.videoId && !row.retired_at && row.privacy === 'public')
    assert.equal(rows.length, 1, slug + ': no unique affirmative public ledger record')
    const track = captions[video.videoId]
    assert.ok(track?.verified_at && track.slug === episode, slug + ': missing matching verified captions')
    const srt = readCaption(episode)
    assert.equal(createHash('sha256').update(srt).digest('hex'), track.srt_sha256, slug + ': verified caption hash differs')
    assert.equal(normalized(video.transcript), transcriptFromSrt(srt), slug + ': transcript diverges from verified captions')
    // If these directions were actually spoken, they belong in the historical
    // caption evidence. They must not be silently edited out of a transcript:
    // fix the recording or review the public publication before activation.
    assert.ok(!productionDirections.test(video.transcript), slug + ': production directions in recording; fix and reverify, do not falsify transcript')
  }
}
