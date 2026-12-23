// Paint Hangul syllables and big message capitals with the colours of the active font.
// The masks are in resources/glyphs. No game headers, as the font tools use this too.
#pragma once

#include "glyph_compose.hpp"

namespace PortGlyphPaint
{
constexpr u32 kHangulFirst = 0xAC00;
constexpr u32 kHangulCount = 11172;
constexpr bool IsHangul(u32 code)
{
    return code >= kHangulFirst && code < kHangulFirst + kHangulCount;
}

// The letter painted in the font; false for another font or a letter without a mask.
bool Paint(PortGlyphCompose::GetGlyphFn getGlyph, void* pContext, u16 letter, PortGlyphCompose::Canvas* pOut);
} // namespace PortGlyphPaint
