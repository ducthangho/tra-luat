import { readFileSync } from 'node:fs';
import { parseFragment } from './node_modules/parse5/dist/index.js';

const input = JSON.parse(readFileSync(0, 'utf8'));
if (typeof input !== 'string' || input.length > 12 * 1024 * 1024) {
  throw new Error('Invalid HTML stream');
}
const tree = parseFragment(input, { sourceCodeLocationInfo: true, scriptingEnabled: true });
const events = [];
const html = 'http://www.w3.org/1999/xhtml';
const boundaries = new Set(
  'address article aside blockquote br dd div dl dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr li main nav ol p pre section table td th tr ul'.split(' '),
);
const inactive = new Set(
  'iframe noembed noframes noscript plaintext pre script style template textarea title xmp'.split(' '),
);
function emit(kind, location, value, namespace = '', hidden = false) {
  events.push([kind, location?.startOffset ?? null, location?.endOffset ?? null, value, namespace, hidden]);
}

// DOM order matters at integration points and when the tree builder inserts
// or rearranges elements. Template content is outside the displayed tree.
const stack = [{ node: tree, hidden: false }];
while (stack.length) {
  const entry = stack.pop();
  const { node, hidden } = entry;
  const location = node.sourceCodeLocation;
  if (entry.close) {
    emit('close', location?.endTag, node.tagName, node.namespaceURI, hidden);
  } else if (node.nodeName === '#comment') {
    emit('comment', location, '');
  } else if (node.nodeName === '#text') {
    emit('text', location, node.value, '', hidden);
  } else {
    const { tagName, namespaceURI } = node;
    const boundary = namespaceURI === html && boundaries.has(tagName);
    if (tagName) emit(boundary ? 'open' : 'element', location?.startTag, tagName, namespaceURI, hidden);
    if (boundary) stack.push({ node, hidden, close: true });
    const hideChildren = hidden || (namespaceURI === html && inactive.has(tagName));
    for (let i = (node.childNodes?.length ?? 0) - 1; i >= 0; --i) {
      stack.push({ node: node.childNodes[i], hidden: hideChildren });
    }
  }
}
process.stdout.write(JSON.stringify(events));
