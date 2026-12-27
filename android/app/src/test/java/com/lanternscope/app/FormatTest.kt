package com.lanternscope.app

import org.junit.Assert.assertEquals
import org.junit.Test

class FormatTest {
    @Test fun formatsGiB() {
        assertEquals("1.0 GiB", sizeText(1073741824.0))
        assertEquals("2.5 GiB", sizeText(2684354560.0))
    }
}
