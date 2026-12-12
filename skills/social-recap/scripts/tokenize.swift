// Split texts into words with Apple NaturalLanguage, on this Mac only.
// Usage: swift tokenize.swift <texts.json> <tokens.json>. Input: a JSON list of strings. Output: a list of word lists.
import Foundation
import NaturalLanguage

let inputURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outputURL = URL(fileURLWithPath: CommandLine.arguments[2])
let texts = try JSONSerialization.jsonObject(with: Data(contentsOf: inputURL)) as! [String]
let tokens: [[String]] = texts.map { text in
    let tokenizer = NLTokenizer(unit: .word)
    tokenizer.string = text
    if let language = NLLanguageRecognizer.dominantLanguage(for: text) {
        tokenizer.setLanguage(language)
    }
    return tokenizer.tokens(for: text.startIndex..<text.endIndex).map { String(text[$0]) }
}
try JSONSerialization.data(withJSONObject: tokens).write(to: outputURL)
