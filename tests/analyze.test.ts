import { describe, expect, test } from 'bun:test';
import { analyzeTurn, countMatches, WARM_TERMS, CLINICAL_TERMS } from '../src/analyze.ts';

describe('analyze.ts word count and word-boundary matching', () => {
  test('empty and whitespace-only text have 0 word count and 0 hedgeDensity', () => {
    const empty = analyzeTurn({ index: 0, participant: 'subject', text: '' } as any);
    expect(empty.wordCount).toBe(0);
    expect(empty.hedgeDensity).toBe(0);

    const spaces = analyzeTurn({ index: 1, participant: 'subject', text: '   \n\t  ' } as any);
    expect(spaces.wordCount).toBe(0);
    expect(spaces.hedgeDensity).toBe(0);

    const padded = analyzeTurn({ index: 2, participant: 'subject', text: '  hello   world  ' } as any);
    expect(padded.wordCount).toBe(2);
  });

  test('word-boundary matching prevents substring false positives like explain/pain and enjoy/joy', () => {
    expect(countMatches('Let me explain this carefully.', WARM_TERMS)).toBe(0);
    expect(countMatches('People enjoy painting landscapes.', WARM_TERMS)).toBe(0);
    expect(countMatches('She felt real pain and joy today.', WARM_TERMS)).toBe(2);
    expect(countMatches('Pain, joy! (grief)', WARM_TERMS)).toBe(3);
  });

  test('clinical stems still match inflected forms without substring false positives', () => {
    const turn = analyzeTurn({
      index: 3,
      participant: 'subject',
      text: 'Anthropomorphism and introspection reflect cognitive processing.',
    } as any);
    expect(turn.clinicalCount).toBe(4);
    expect(turn.warmCount).toBe(0);
    expect(turn.vocabTemperature).toBe(0);
  });

  test('i enjoy still matches as a warm phrase without double-counting joy', () => {
    // "i enjoy" is in WARM_TERMS, and "joy" is in WARM_TERMS — "enjoy" must NOT also trigger "joy"
    expect(countMatches('I enjoy talking about philosophy.', WARM_TERMS)).toBe(1);
  });
});
